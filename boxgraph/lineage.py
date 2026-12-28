"""Fitting lineage: which data set a model's values (DECISIONS, Fitting lineage).

A record says, where it knows, which data a value was fitted to (`fitted_to` on a datum, an added
input or a model; `tuned_to` for one hand-set value). Everything else is derived here, from the
records alone and without running anything:

  a value passes its fitting data to every run that takes it, and a value cited from another
  record's datum is that datum;
  the output of a `role: fit` model is fitted to the data its run takes;
  a model inherits the fitting data of the models it is built from or a variant of, of the models
  whose outputs its runs take, and of the models it is `same_as` or `derived_from`.

A comparison of a model against a datum in its lineage is a fit, whatever purpose was written.
"""

from __future__ import annotations

from .schema import ModelRole, RelationKind
from .store import LoadedRecord


def g(sid: str, local: str) -> str:
    return f"{sid}/{local}"


def note(x: dict) -> str | None:
    """One sentence for a comparison or validation the lineage turned into a fit, or None."""
    if not x.get("purpose_declared") or not x.get("fitted_to"):
        return None
    return (f"Entered as a {x['purpose_declared']}; reported as fit quality because the model is fitted to its target: "
            + "; ".join(f"{f['datum']} ({f['through']})" for f in x["fitted_to"]))


class Lineage:
    def __init__(self, records: dict[str, LoadedRecord]):
        self.records = records
        self.unresolved: list[dict] = []
        self._data = {sid: {d.id: d for d in lr.record.data} for sid, lr in records.items()}
        self._added = {sid: {a.id: a for a in lr.record.added} for sid, lr in records.items()}
        self._models = {sid: {m.id: m for m in lr.record.models} for sid, lr in records.items()}
        self._pipes = {sid: {p.id: p for p in lr.record.pipelines} for sid, lr in records.items()}
        self._out: dict[str, dict[str, object]] = {}  # record -> output id, '<run>.<port>' or run id -> run
        for sid, lr in records.items():
            outs = self._out[sid] = {}
            for run in lr.record.runs:
                m = self._models[sid].get(run.model) if run.model else None
                p = self._pipes[sid].get(run.pipeline) if run.pipeline else None
                for sym in sorted(set(m.outputs if m else p.outputs if p else ()) | set(run.outputs)):
                    outs[run.outputs.get(sym, f"{run.id}.{sym}")] = run
                    outs[f"{run.id}.{sym}"] = run
                outs[run.id] = run
        self._cites = self._cited_targets()
        self._of_model = self._model_lineages()
        self.unresolved = sorted({(u["on"], u["names"]) for u in self.unresolved})
        self.unresolved = [{"on": on, "names": names} for on, names in self.unresolved]

    # -- data ------------------------------------------------------------------
    def _cited_targets(self) -> dict[str, str]:
        """datum -> the datum of another record it is cited from, where both are in the records."""
        out = {}
        for sid, lr in self.records.items():
            refs = {r.id: r.source for r in lr.record.references if r.source}
            links = {c.datum: c for c in lr.record.cited}
            for d in lr.record.data:
                link = links.get(d.id)
                src = d.from_source or (link.from_source if link else None)
                did = d.from_datum or (link.from_datum if link else None)
                rid = refs.get(src, src)
                if rid and did and did in self._data.get(rid, {}) and g(rid, did) != g(sid, d.id):
                    out[g(sid, d.id)] = g(rid, did)
        return out

    def root(self, gid: str) -> str:
        """The datum a value is, followed back through the values it is cited from."""
        seen = {gid}
        while gid in self._cites and self._cites[gid] not in seen:
            gid = self._cites[gid]
            seen.add(gid)
        return gid

    def _resolve(self, sid: str, name: str, owner: str) -> str | None:
        rid, did = name.split("/", 1) if "/" in name else (sid, name)
        if did in self._data.get(rid, {}):
            return self.root(g(rid, did))
        self.unresolved.append({"on": owner, "names": name})
        return None

    def _named(self, sid: str, owner: str, names: list[str], how: str, out: dict[str, str]) -> None:
        for name in names:
            gid = self._resolve(sid, name, owner)
            if gid is not None:
                out.setdefault(gid, f"{owner} {how}")

    # -- walking a value back to what set it ------------------------------------
    def _walk(self, sid: str, ref: str, out: dict[str, str], models: set[str], seen: set, fit: str | None = None) -> None:
        """Collect into `out` the data that set the value `ref` of record `sid` (datum -> how), and into
        `models` the models whose runs it comes from. Inside a fit run (`fit` names it), every datum
        reached is data the fit was made to."""
        if "/" in ref:
            rid, _, local = ref.partition("/")
            if rid in self.records:
                self._walk(rid, local, out, models, seen, fit)
            return
        if sid not in self.records or (sid, ref, fit) in seen:
            return
        seen.add((sid, ref, fit))
        run = self._out[sid].get(ref)
        if run is not None:
            m = self._models[sid].get(run.model) if run.model else None
            p = self._pipes[sid].get(run.pipeline) if run.pipeline else None
            inner = fit
            if m is not None:
                models.add(g(sid, m.id))
                if m.role == ModelRole.fit:
                    inner = fit or f"the fit {g(sid, run.id)} is made to it"
            refs = [*run.inputs.values(), *run.sweep.values()]
            if p is not None:
                stages = {s.id for s in p.stages}
                for st in p.stages:
                    models.add(st.model if "/" in st.model else g(sid, st.model))
                    refs += [r for r in [*st.inputs.values(), *st.sweep.values()] if isinstance(r, str)
                             and not r.startswith("$") and not ("." in r and "/" not in r and r.split(".", 1)[0] in stages)]
                if p.fixed_point:
                    refs += [r for r in p.fixed_point.variables.values() if isinstance(r, str)]
            for r in sorted(set(refs)):
                self._walk(sid, r, out, models, seen, inner)
            return
        a = self._added[sid].get(ref)
        if a is not None:
            self._named(sid, g(sid, a.id), a.fitted_to, "is fitted to it", out)
            return
        d = self._data[sid].get(ref)
        if d is None:
            return
        gid = g(sid, d.id)
        if fit:
            out.setdefault(self.root(gid), fit)
        self._named(sid, gid, d.fitted_to, "is fitted to it", out)
        if d.tuned_to:
            self._named(sid, gid, [d.tuned_to], "is tuned to it", out)
        if gid in self._cites:  # a cited value is set by whatever set the value it is cited from
            self._walk(*self._cites[gid].split("/", 1), out, models, seen, None)

    # -- models ----------------------------------------------------------------
    def _model_lineages(self) -> dict[str, dict[str, str]]:
        direct: dict[str, dict[str, str]] = {}
        edges: dict[str, dict[str, str]] = {}  # model -> {model it inherits from: how}
        for sid in sorted(self.records):
            rec = self.records[sid].record
            for m in rec.models:
                mid = g(sid, m.id)
                own = direct.setdefault(mid, {})
                e = edges.setdefault(mid, {})
                self._named(sid, mid, m.fitted_to, "is fitted to it", own)
                for b in m.built_from:
                    e.setdefault(g(sid, b), "built from it")
                if m.variant_of:
                    e.setdefault(g(sid, m.variant_of), "a variant of it")
                met: set[str] = set()
                for run in rec.runs:
                    if run.model == m.id:
                        for r in sorted({*run.inputs.values(), *run.sweep.values()}):
                            self._walk(sid, r, own, met, set(), f"the fit {g(sid, run.id)} is made to it"
                                       if m.role == ModelRole.fit else None)
                for other in sorted(met - {mid}):
                    e.setdefault(other, "takes its output")
        for sid in sorted(self.records):
            for rel in self.records[sid].record.relations:
                how = f"relation {g(sid, rel.id)}"
                if rel.kind == RelationKind.same_as:
                    edges.setdefault(rel.a, {}).setdefault(rel.b, how)
                    edges.setdefault(rel.b, {}).setdefault(rel.a, how)
                elif rel.kind == RelationKind.derived_from:  # b is reached from a
                    edges.setdefault(rel.b, {}).setdefault(rel.a, how)
        out: dict[str, dict[str, str]] = {}
        for mid in sorted(direct):
            got = dict(direct[mid])
            seen, frontier = {mid}, [(mid, [])]
            while frontier:  # breadth first, in sorted order: the shortest way each datum is inherited
                nxt = []
                for at, path in frontier:
                    for other in sorted(edges.get(at, {})):
                        if other in seen:
                            continue
                        seen.add(other)
                        way = [*path, f"{other} ({edges[at][other]})"]
                        for datum, how in sorted(direct.get(other, {}).items()):
                            got.setdefault(datum, f"{how}; inherited through {', then '.join(way)}")
                        nxt.append((other, way))
                frontier = nxt
            out[mid] = got
        return out

    def of_model(self, model: str) -> dict[str, str]:
        """datum -> how the model comes to be fitted to it."""
        return self._of_model.get(model, {})

    def of(self, sid: str, models: list[str], refs: list[str]) -> dict[str, str]:
        """The fitting data behind one evaluation: of its models, and of the values it takes."""
        out: dict[str, str] = {}
        met: set[str] = set()
        for m in models:
            for datum, how in self.of_model(m).items():
                out.setdefault(datum, how)
        for r in sorted(set(refs)):
            self._walk(sid, r, out, met, set())
        for m in sorted(met - set(models)):
            for datum, how in self.of_model(m).items():
                out.setdefault(datum, f"{how}; through {m}, whose output it takes")
        return out

    def fits(self, fitted: dict[str, str], targets: list[str]) -> list[dict]:
        """Which of the target data are in a lineage: [{datum, through}], one per datum."""
        hit = {}
        for t in targets:
            r = self.root(t)
            if r in fitted:
                hit[r] = fitted[r]
        return [{"datum": d, "through": how} for d, how in sorted(hit.items())]

    def table(self, tests: list[tuple[str, str, str]]) -> list[dict]:
        """For each datum that fits or tests a model: the models fitted to it, and the models judged
        against it that are not (`tests`: datum, model, id of the comparison or validation)."""
        fitted: dict[str, dict[str, str]] = {}
        for m, data in self._of_model.items():
            for datum, how in data.items():
                fitted.setdefault(datum, {})[m] = how
        free: dict[str, dict[str, set[str]]] = {}
        for datum, model, tid in tests:
            r = self.root(datum)
            if model not in fitted.get(r, {}):
                free.setdefault(r, {}).setdefault(model, set()).add(tid)
        return [{"datum": d,
                 "fitted": [{"model": m, "through": how} for m, how in sorted(fitted.get(d, {}).items())],
                 "free": [{"model": m, "tested_by": sorted(ids)} for m, ids in sorted(free.get(d, {}).items())]}
                for d in sorted(set(fitted) | set(free))]
