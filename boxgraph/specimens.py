"""Specimen identity (DECISIONS, Specimen identity).

A datum or a run may say which specimen it is of (`specimen`: the label the source gives it).
`corpora/<name>/specimens.yaml`, beside the records folder, says which labels of which records are one
specimen and what it is. With that, the build can list what was measured on each specimen, within
and across records. What a specimen is in a field is the corpus's content, never this package's.
"""

from __future__ import annotations

from .schema import Specimen
from .store import LoadedRecord, model_by_id

JOINT = 3  # distinct quantities measured on one specimen from which it is a candidate for a joint test


def label_map(specimens: list[Specimen]) -> dict[tuple[str, str], str]:
    return {(x.record, x.label): s.id for s in specimens for x in s.labels}


def specimen_id(sid: str, label: str, labels: dict[tuple[str, str], str]) -> str:
    """The corpus's id for a record's label; a label the corpus does not map is a specimen of that record."""
    return labels.get((sid, label), f"{sid}:{label}")


def value_specimens(lr: LoadedRecord, labels: dict[tuple[str, str], str]) -> dict[str, str]:
    """value id -> specimen id, for the data that name a specimen and the outputs of the runs made on one:
    a run's outputs are of the specimen the run names, or else of the one specimen its inputs share."""
    sid = lr.record.source.id
    out = {d.id: specimen_id(sid, d.specimen, labels) for d in lr.record.data if d.specimen}
    runs = sorted(lr.record.runs, key=lambda r: r.id)
    for _ in range(len(runs) + 1):  # outputs feed later runs: repeat until nothing changes
        changed = False
        for r in runs:
            if r.specimen:
                sp = specimen_id(sid, r.specimen, labels)
            else:
                used = {out[v] for v in [*r.inputs.values(), *r.sweep.values()] if v in out}
                sp = next(iter(used)) if len(used) == 1 else None
            if sp is None:
                continue
            m = model_by_id(lr, r.model) if r.model else None
            p = next((x for x in lr.record.pipelines if x.id == r.pipeline), None) if r.pipeline else None
            for sym in sorted(m.outputs if m else p.outputs if p else r.outputs):
                oid = r.outputs.get(sym, f"{r.id}.{sym}")
                if out.get(oid) != sp:
                    out[oid], changed = sp, True
        if not changed:
            break
    return out


def run_specimens(lr: LoadedRecord, of: dict[str, str]) -> dict[str, str]:
    """run id -> specimen id, for the runs whose outputs are of one specimen."""
    out = {}
    for r in lr.record.runs:
        got = {of[v] for v in of if v in set(r.outputs.values()) or v.startswith(f"{r.id}.")}
        if len(got) == 1:
            out[r.id] = next(iter(got))
    return out


def unused_labels(lr: LoadedRecord, specimens: list[Specimen]) -> list[tuple[str, str]]:
    """(specimen id, label) the corpus gives for this record that none of its data or runs carries."""
    sid = lr.record.source.id
    used = {d.specimen for d in lr.record.data if d.specimen} | {r.specimen for r in lr.record.runs if r.specimen}
    return sorted((s.id, x.label) for s in specimens for x in s.labels if x.record == sid and x.label not in used)


def summary(records: dict[str, LoadedRecord], specimens: list[Specimen]) -> list[dict]:
    """Every specimen some value names: what it is, the data and runs on it in each record, the distinct
    quantities measured on it (under canonical ids where mapped), and whether those are enough for a joint test."""
    labels = label_map(specimens)
    known = {s.id: s for s in specimens}
    out: dict[str, dict] = {}
    for sid in sorted(records):
        lr = records[sid]
        canon = {q.id: q.canonical for q in lr.record.quantities if q.canonical}
        of = value_specimens(lr, labels)
        data = {d.id: d for d in lr.record.data}
        for vid in sorted(of):
            s = known.get(of[vid])
            e = out.setdefault(of[vid], {
                "id": of[vid], "what": s.what if s else None, "preparation": s.preparation if s else None,
                "treatment": s.treatment if s else None,
                "labels": [x.model_dump() for x in s.labels] if s else [{"record": sid, "label": of[vid].split(":", 1)[1]}],
                "records": [], "data": [], "computed": [], "runs": [], "measured": []})
            if sid not in e["records"]:
                e["records"].append(sid)
            d = data.get(vid)
            if d is None:
                e["computed"].append(f"{sid}/{vid}")
                continue
            q = canon.get(d.quantity) or f"{sid}/{d.quantity}"
            e["data"].append({"datum": f"{sid}/{vid}", "quantity": q, "origin": d.origin.value})
            if q not in e["measured"]:
                e["measured"].append(q)
        for rid, sp in sorted(run_specimens(lr, of).items()):
            out[sp]["runs"].append(f"{sid}/{rid}")
    for e in out.values():
        e["measured"].sort()
        e["joint_candidate"] = len(e["measured"]) >= JOINT
    return [out[k] for k in sorted(out)]


def note(a: str | None, b: str | None) -> str | None:
    """What to say of a comparison whose two sides are of different specimens; nothing where they agree or one is unknown."""
    if a is None or b is None or a == b:
        return None
    return f"the two sides are of different specimens: computed on {a}, printed for {b}"
