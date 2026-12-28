"""Models run where no record asked: on the observations of a question, and under a corpus's protocols
(DECISIONS, Model x observation matrix; Protocols).

Both rest on the quantity registry: a model can be run on an observation, or under a protocol, when its
ports are the same canonical quantities. The other inputs are those of a run the model's record already
holds. What does not correspond is listed, never guessed. These are results of this work: no paper is
judged by them, and they enter no paper's tallies.
"""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from . import units as U
from .engine import Builder, Value, _cond_equal
from .lineage import Lineage
from .registry import canon_map
from .schema import Comparison, ComparisonPurpose, Protocol, Run
from .store import LoadedRecord, load_protocols, load_registry

LABEL = "results of this work: run by the build, not by any paper, and no paper is judged by them"


def _magnitude(text: str, unit: str) -> float:
    """A value written with its unit ('250 K'), in another unit."""
    q = U.ureg.Quantity(str(text))
    return float(q.to(unit).magnitude if not q.dimensionless or unit not in ("", "dimensionless") else q.magnitude)


def _models_giving(records: dict[str, LoadedRecord], sound: set[str], canonical: str) -> list[tuple[str, object, str]]:
    """(record, model, output symbol) of every runnable model with an output that is this canonical quantity."""
    out = []
    for sid in sorted(sound):
        canon = canon_map(records[sid])
        for m in sorted(records[sid].record.models, key=lambda m: m.id):
            if not m.runnable or m.id not in records[sid].model_code:
                continue
            for sym in sorted(m.outputs):
                if canon.get(m.outputs[sym].quantity) == canonical:
                    out.append((sid, m, sym))
    return out


def _baseline(lr: LoadedRecord, model):
    """The run the model's other inputs are taken from: its first run, by id, that sweeps nothing."""
    runs = sorted((r for r in lr.record.runs if r.model == model.id), key=lambda r: (bool(r.sweep), r.id))
    return runs[0] if runs else None


def _inputs_of(lr: LoadedRecord, model, canonical: str) -> list[str]:
    canon = canon_map(lr)
    return sorted(s for s, p in model.inputs.items() if canon.get(p.quantity) == canonical and not p.curve)


class _Runner:
    """One model run at values given from outside, its other inputs those of its baseline run."""

    def __init__(self, lr: LoadedRecord, model, base, values: dict[str, Value], cache_dir, tag: str):
        self.lr, self.model, self.base, self.tag = lr, model, base, tag
        self.builder = Builder(lr, cache_dir=cache_dir)
        self.vals = dict(values)
        self.n = 0

    def at(self, given: dict[str, float], out: str) -> float:
        """The output `out`, one number, with the inputs `given` (symbol -> value in the port's unit)."""
        v = self.run(given, out)
        if v.value is None:
            raise ValueError(f"output {out} is not a single value")
        return v.value

    def run(self, given: dict[str, float], out: str) -> Value:
        """The output `out`, a number or a curve, with the inputs `given` (symbol -> value in the port's unit)."""
        inputs = {s: v for s, v in {**self.base.inputs, **self.base.sweep}.items() if s not in given}
        for sym, x in sorted(given.items()):
            port = self.model.inputs[sym]
            vid = f"{self.tag}.{self.n}.{sym}"
            self.vals[vid] = Value(id=vid, quantity=port.quantity, unit=port.unit, scale=port.scale, origin="assumed",
                                   kind="printed", value=float(x))
            inputs[sym] = vid
        swept = sorted(set(self.base.sweep) - set(given))
        if swept:
            raise ValueError(f"its run {self.base.id} sweeps {', '.join(swept)}, which nothing here sets")
        run = Run(id=f"{self.tag}.{self.n}", model=self.model.id, inputs=inputs, settings=dict(self.base.settings),
                  replicates=self.base.replicates)
        self.n += 1
        res, new = self.builder._do_run_now(run, self.vals)
        if not res.ok:
            raise ValueError(res.error or "the run failed")
        return new[f"{run.id}.{out}"]


def _baseline_value(runner: _Runner, sym: str, unit: str) -> float | None:
    v = runner.vals.get(runner.base.inputs.get(sym, ""))
    try:
        return U.convert(v.value, v.unit, unit) if v is not None and v.value is not None else None
    except U.UnitError:
        return None


# --------------------------------------------------------------------------
# Ranges and referents of model inputs
# --------------------------------------------------------------------------


def _bound(records: dict[str, LoadedRecord], sid: str, bound, end: str, unit: str) -> dict:
    """One end of a range, in the port's unit, with the datum behind it."""
    from .validate import bound_value

    rid, did = bound.datum.split("/", 1) if "/" in bound.datum else (sid, bound.datum)
    lr = records.get(rid)
    ref = next((x for x in [*lr.record.data, *lr.record.added] if x.id == did), None) if lr is not None else None
    if ref is None or getattr(ref, "printed", None) is None:
        raise ValueError(f"{rid}/{did} is not a single printed value of the build")
    cite = getattr(ref, "citation", None)
    return {"value": bound_value(ref, end, unit), "datum": f"{rid}/{did}", "kind": bound.kind, "printed": ref.printed,
            "page": cite.page if cite is not None else None}


def model_ranges(records: dict[str, LoadedRecord], sound: set[str], values: dict[str, dict[str, Value]]) -> tuple[list[dict], list[dict]]:
    """(ranges, referents): every model input that declares a range, with its bounds in the port's unit and
    where the model's own run sits in it; and every input that says what it stands for (DECISIONS, Ranges
    and referents). Sampling a range is not done here."""
    ranges, referents = [], []
    for sid in sorted(sound):
        for m in sorted(records[sid].record.models, key=lambda m: m.id):
            base = _baseline(records[sid], m)
            for sym, port in sorted(m.inputs.items()):
                if port.referent is not None:
                    referents.append({"model": f"{sid}/{m.id}", "input": sym, **port.referent.model_dump(exclude_none=True)})
                if port.range is None:
                    continue
                e = {"model": f"{sid}/{m.id}", "input": sym, "quantity": port.quantity, "unit": port.unit, "scale": port.range.scale,
                     "referent": port.referent.model_dump(exclude_none=True) if port.referent else None, "baseline": None}
                try:
                    e["lower"] = _bound(records, sid, port.range.lower, "lower", port.unit)
                    e["upper"] = _bound(records, sid, port.range.upper, "upper", port.unit)
                except Exception as err:  # noqa: BLE001  said with the range, not raised
                    e["error"] = str(err)
                    ranges.append(e)
                    continue
                v = values.get(sid, {}).get(base.inputs.get(sym, "")) if base is not None else None
                if v is not None and v.value is not None:
                    try:
                        x = U.convert(v.value, v.unit, port.unit, v.scale, "linear")
                        e["baseline"] = {"run": f"{sid}/{base.id}", "value": x, "inside": e["lower"]["value"] <= x <= e["upper"]["value"]}
                    except U.UnitError:
                        pass
                ranges.append(e)
    return ranges, referents


# --------------------------------------------------------------------------
# Protocols
# --------------------------------------------------------------------------


def protocol_results(records: dict[str, LoadedRecord], sound: set[str], values: dict[str, dict[str, Value]],
                     protocols: list[Protocol], cache_dir=None) -> list[dict]:
    """Each protocol run on every model with an input that is the varied quantity and an output that is the
    observed one. `values`: record -> its built values."""
    out = []
    for p in protocols:
        entry = {"id": p.id, "title": p.title, "vary": p.vary, "unit": p.unit, "values": list(p.values),
                 "observe": p.observe, "set": dict(sorted(p.set.items())), "label": LABEL, "results": [], "cannot": []}
        for sid, m, sym in _models_giving(records, sound, p.observe):
            gid = f"{sid}/{m.id}"
            ins = _inputs_of(records[sid], m, p.vary)
            base = _baseline(records[sid], m)
            if len(ins) != 1:
                entry["cannot"].append({"model": gid, "why": f"no input of it is {p.vary}" if not ins else
                                        f"more than one input of it is {p.vary}: {', '.join(ins)}"})
                continue
            if base is None:
                entry["cannot"].append({"model": gid, "why": "its record holds no run of it to take the other inputs from"})
                continue
            port, runner = m.inputs[ins[0]], _Runner(records[sid], m, base, values[sid], cache_dir, f"protocol.{p.id}.{m.id}")
            try:
                fixed, not_set = {}, []
                for cid, text in sorted(p.set.items()):
                    syms = _inputs_of(records[sid], m, cid)
                    if len(syms) == 1:
                        fixed[syms[0]] = _magnitude(text, m.inputs[syms[0]].unit)
                    else:
                        not_set.append(cid)
                xs = [_magnitude(f"{x} {p.unit}", port.unit) for x in p.values]
                ys = [runner.at({**fixed, ins[0]: x}, sym) for x in xs]
                ends = []  # the same protocol with each ranged input at either end of its range, one at a time
                for rsym, rport in sorted(m.inputs.items()):
                    if rport.range is None or rsym == ins[0] or rsym in fixed:
                        continue
                    lo, hi = (_bound(records, sid, getattr(rport.range, end), end, rport.unit)["value"] for end in ("lower", "upper"))
                    ends.append({"input": rsym, "lower": [runner.at({**fixed, ins[0]: x, rsym: lo}, sym) for x in xs],
                                 "upper": [runner.at({**fixed, ins[0]: x, rsym: hi}, sym) for x in xs]})
            except Exception as e:  # noqa: BLE001  a unit that does not convert, or a run that fails: said, not raised
                entry["cannot"].append({"model": gid, "why": str(e)})
                continue
            own = _baseline_value(runner, ins[0], port.unit)
            entry["results"].append({
                "model": gid, "input": ins[0], "output": sym, "x": xs, "x_unit": port.unit, "y": ys,
                "y_unit": m.outputs[sym].unit, "baseline_run": f"{sid}/{base.id}", "not_set": not_set, "range_ends": ends,
                # a point at the value the record's own run uses repeats the paper; the others are predictions
                "reported": [own is not None and abs(x - own) <= 1e-9 * max(abs(x), abs(own), 1e-300) for x in xs]})
        out.append(entry)
    return out


def corpus_protocols(root: Path, records, sound, builds, cache_dir=None) -> list[dict]:
    protocols = load_protocols(root)
    if not protocols:
        return []
    return protocol_results(records, sound, {sid: builds[sid].values for sid in sound}, protocols, cache_dir)


# --------------------------------------------------------------------------
# The model x observation matrix of a question
# --------------------------------------------------------------------------

CHECKED, NOT_COMPARABLE, OWN_INPUTS = "checked", "not comparable", "own inputs"


class _Built(dict):
    """record -> (its built values,), built when first asked for: what a value's reference is resolved from."""

    def __init__(self, values, sound):
        super().__init__()
        self._values, self._sound = values, sound

    def __contains__(self, sid) -> bool:
        return sid in self._sound

    def __missing__(self, sid):
        self[sid] = (self._values(sid),)
        return self[sid]


def _stated_with(records: dict[str, LoadedRecord], sound: set[str], reg) -> dict[str, set[str]]:
    """canonical quantity -> the canonical quantities some value of it, in a sound record, is stated at:
    its conditions and the index of its table."""
    out: dict[str, set[str]] = {}
    for sid in sorted(sound):
        canon = canon_map(records[sid])
        for d in records[sid].record.data:
            c = canon.get(d.quantity)
            if c not in reg:
                continue
            table = getattr(d, "table", None)
            keys = [*(d.conditions or {}), *([table.index_quantity] if table is not None else [])]
            out.setdefault(c, set()).update(canon[k] for k in keys if canon.get(k) in reg)
    return out


def _within(a: str, b: str, tolerance: str | None) -> bool:
    """Two printed values of a condition are the same, or no further apart than a stated tolerance."""
    if _cond_equal(a, b):
        return True
    if tolerance is None:
        return False
    try:
        qa, qb, qt = (U.ureg.Quantity(str(x)).to_base_units() for x in (a, b, tolerance))
        return qa.dimensionality == qb.dimensionality and abs(qa.magnitude - qb.magnitude) <= abs(qt.magnitude) * (1 + 1e-9)
    except Exception:  # noqa: BLE001  a condition that is not a number with a unit is the same only as printed
        return False


def _inside(computed, printed) -> bool | None:
    """Whether a computed value lies in the printed interval (a spread, a range, a figure's reading band);
    None where the value is printed with its digits alone, which are not an interval of the measurement."""
    if printed is None or not printed.has_precision or printed.how in ("digits", "none") or not isinstance(computed, (int, float)):
        return None
    return bool(printed.lo <= computed <= printed.hi)


def question_matrix(root: str | Path, question: dict, cache_dir=None) -> dict:
    """Every model whose output is an observation's canonical quantity, run at the observation's own
    conditions and judged against it; where it cannot be put at them, the cell says why and is not scored
    (DECISIONS, Model x observation matrix). `question`: {id, title, observations: ['<record>/<datum>'],
    models?, within?: {<canonical condition>: '<tolerance with unit>'}}."""
    from .synthesis import _absolute, _load, _trace_provenance_refs, _Unchecked
    from .validate import validate

    root = Path(root)
    records, _ = _load(root)
    reg = load_registry(root) or {}
    lineage = Lineage(records)
    sound = {sid for sid in sorted(records) if validate(records[sid], run=False).sound}
    only = set(question.get("models") or [])
    observations = list(question.get("observations") or [])
    within = {str(k): str(v) for k, v in sorted((question.get("within") or {}).items())}
    out = {"question": question.get("id"), "title": question.get("title"), "observations": observations, "within": within,
           "models": [], "cells": [], "missing": [], "label": LABEL}
    built: dict[str, dict[str, Value]] = {}
    stated_with = _stated_with(records, sound, reg)

    def values(sid: str) -> dict[str, Value]:
        if sid not in built:
            b = Builder(records[sid], cache_dir=cache_dir, lineage=lineage).build()
            if b.problems:
                raise ValueError(f"{sid} does not build: {b.problems[0]}")
            built[sid] = b.values
        return built[sid]

    evaluated = _Built(values, sound)

    def missing(obs, why):
        out["missing"].append({"observation": obs, "model": None, "why": why})

    for obs in observations:
        ro, _, did = obs.partition("/")
        d = next((d for d in records[ro].record.data if d.id == did), None) if ro in sound else None
        if d is None:
            missing(obs, "no such datum in a sound record")
            continue
        canon_o = canon_map(records[ro])
        co = canon_o.get(d.quantity)
        if co not in reg:
            missing(obs, f"its quantity {ro}/{d.quantity} is not mapped to the corpus registry, so no model's output can be matched to it")
            continue
        try:
            ov = values(ro)[did]
        except (ValueError, KeyError) as e:
            missing(obs, str(e))
            continue
        index_c = canon_o.get(ov.index_quantity) if ov.is_table else None
        if ov.is_table and index_c not in reg:
            missing(obs, f"its index {ro}/{ov.index_quantity} is not mapped to the corpus registry")
            continue
        # the observation's conditions under canonical quantities, and those its record has not mapped
        stated = {canon_o[k]: (k, str(text)) for k, text in sorted(ov.conditions.items()) if canon_o.get(k) in reg}
        unmapped = sorted(f"{ro}/{k}" for k in ov.conditions if canon_o.get(k) not in reg)
        requires = list(reg[co].requires)
        for sid, m, sym in _models_giving(records, sound, co):
            gid = f"{sid}/{m.id}"
            if only and gid not in only:
                continue
            if gid not in out["models"]:
                out["models"].append(gid)
            lr, port = records[sid], m.outputs[sym]
            canon_m = canon_map(lr)
            base = _baseline(lr, m)
            cell = {"model": gid, "observation": obs, "output": sym, "status": NOT_COMPARABLE, "reason": None,
                    "role": m.role.value, "caveats": [], "notes": [], "purpose": None, "fitted_to": [], "verdict": None,
                    "verdict_note": None, "computed_value": None, "printed_text": None, "difference": None, "miss": None,
                    "per_value": None, "inside_printed_interval": None, "set": {}, "given": {}, "swept": None, "over": None,
                    "not_set": [], "unmapped_conditions": unmapped, "baseline_run": f"{sid}/{base.id}" if base else None,
                    "own_record": sid == ro, "dof": None}
            out["cells"].append(cell)
            if base is None:
                cell["reason"] = "its record holds no run of it to take the other inputs from"
                continue
            notes: list[str] = []
            ctx = (sid, None, None, notes, sound, evaluated, None, records)
            try:
                # 1. where the observation is a series: the input, or the curve output, that is its index
                sweep, pv = None, ov
                if ov.is_table:
                    axis = canon_m.get(port.curve.quantity) if port.curve else None
                    syms = _inputs_of(lr, m, index_c)
                    if port.curve:
                        if axis != index_c:
                            raise _Unchecked(f"its output {sym} is a curve over {axis or f'{sid}/{port.curve.quantity}'}, "
                                             f"and the observation is indexed by {index_c}")
                        cell["over"] = index_c
                        pv = _absolute(ctx, ro, pv, index=True, want=port.curve.quantity)
                    elif len(syms) == 1:
                        sweep = cell["swept"] = syms[0]
                        pv = _absolute(ctx, ro, pv, index=True, want=m.inputs[sweep].quantity)
                    else:
                        raise _Unchecked(f"no input of it is {index_c}, the observation's index, and its output is not a curve over it"
                                         if not syms else f"more than one input of it is {index_c}, the observation's index: {', '.join(syms)}")
                elif port.curve:
                    raise _Unchecked(f"its output {sym} is a curve and the observation is a single value")
                # 2. each condition of the observation, on the one input that is the same canonical quantity
                given: dict[str, float] = {}
                for ck, (k, text) in stated.items():
                    syms = [s for s in _inputs_of(lr, m, ck) if s != sweep]
                    if len(syms) > 1:
                        raise _Unchecked(f"more than one input of it is {ck} ({', '.join(syms)}): nothing says which one the "
                                         f"observation's {ck} = {text} is")
                    if not syms:
                        cell["not_set"].append(ck)
                        continue
                    ip = m.inputs[syms[0]]
                    try:
                        q = U.ureg.Quantity(text)
                        cond = Value(id=f"{obs}:{k}", quantity=k, unit=str(q.units), scale="linear", origin=ov.origin,
                                     kind="printed", value=float(q.magnitude))
                    except Exception:  # noqa: BLE001
                        raise _Unchecked(f"the observation's {ck} = {text!r} is not one value with a unit, so it cannot be "
                                         f"set on the model's input {syms[0]}") from None
                    there = _absolute(ctx, ro, cond, index=False, want=ip.quantity)
                    given[syms[0]] = _magnitude(text, ip.unit) if there is cond else U.convert(there.value, there.unit, ip.unit)
                    cell["set"][syms[0]] = text
                cell["given"] = dict(sorted(given.items()))
                # 3. an input the model varies with, of which the observation gives no value: not run at the model's own
                swept_here = {s for r in lr.record.runs if r.model == m.id for s in r.sweep}
                lacking = []
                for s, ip in sorted(m.inputs.items()):
                    c = canon_m.get(ip.quantity)
                    if s in given or s == sweep or ip.curve or c not in reg:
                        continue
                    if c in requires or c in stated_with.get(co, ()) or s in swept_here:
                        lacking.append(f"{c} (its input {s})")
                if lacking:
                    raise _Unchecked(
                        f"the observation gives no value of {', '.join(lacking)}: the model varies with it, and its own "
                        f"value is not the observation's" + (f"; conditions of the observation that are not mapped to "
                                                              f"the registry: {', '.join(unmapped)}" if unmapped else ""))
                # 4. a model that takes nothing of the observation is run at its own inputs, and listed apart
                took = bool(given) or sweep is not None or cell["over"] is not None
                own = not took and (m.role.value != "model" or bool(ov.conditions) or ov.is_table)
                # 5. a condition the quantity requires, for which the model has no input: the one its run holds
                held = values(sid).get(base.outputs.get(sym, f"{base.id}.{sym}"))
                held = {canon_m.get(k, k): str(v) for k, v in sorted(held.conditions.items())} if held is not None else {}
                for r in requires:
                    if _inputs_of(lr, m, r) or r == index_c:
                        continue
                    theirs, ours = stated.get(r, (None, None))[1], held.get(r)
                    if theirs is None:
                        cell["caveats"].append(f"the observation states no {r}, which {co} requires")
                    elif ours is None:
                        cell["caveats"].append(f"the observation is at {r} = {theirs}; the model's run {base.id} states no {r} "
                                               f"and the model has no input for it")
                    elif _cond_equal(theirs, ours):
                        continue
                    elif _within(theirs, ours, within.get(r)):
                        cell["caveats"].append(f"the observation is at {r} = {theirs} and the model's run {base.id} holds "
                                               f"{ours}: taken as the same within {within[r]}, as the question says")
                    elif not own:
                        raise _Unchecked(f"the observation is at {r} = {theirs}; the model's run {base.id} holds {ours} and "
                                         f"the model has no input for {r}")
                if not took and not own:
                    cell["caveats"].append(f"the observation states no conditions: run at the inputs of the model's own run {base.id}")
                # the observation in the convention of the model's output, then the run
                pv = replace(_absolute(ctx, ro, pv, index=False, want=port.quantity), id="observed", conditions={})
                runner = _Runner(lr, m, base, values(sid), cache_dir, f"matrix.{question.get('id')}.{ro}.{did}.{m.id}")
                if sweep is None:
                    cv = replace(runner.run(given, sym), id="computed", quantity=pv.quantity, conditions={})
                    if cv.is_table:
                        cv = replace(cv, index_quantity=pv.index_quantity)
                else:
                    xs = [U.convert(x, pv.index_unit, m.inputs[sweep].unit) for x in pv.index]
                    cv = Value(id="computed", quantity=pv.quantity, unit=port.unit, scale=port.scale, origin="run",
                               kind="output", index=list(pv.index), index_quantity=pv.index_quantity,
                               index_unit=pv.index_unit, values=[runner.at({**given, sweep: x}, sym) for x in xs])
                refs = sorted({vid for s, vid in base.inputs.items() if s not in given and s != sweep})
                fitted = lineage.fits(lineage.of(sid, [gid], refs), [obs])
                purpose = ComparisonPurpose.fit_quality if fitted else ComparisonPurpose.validation
                # judged as a comparison in a record is: curves at the same x values, a measurement on its printed spread
                cr = runner.builder._compare(Comparison(id="cell", purpose=purpose, computed="computed", printed="observed"),
                                             {"computed": cv, "observed": pv})
                if not cr.ok:
                    raise _Unchecked(f"{cr.error}: the model's curve has no value at each x of the observation, and curves "
                                     f"are compared at the same x values" if cell["over"] else cr.error or "the comparison failed")
            except Exception as e:  # noqa: BLE001  said in the cell, not raised
                cell["reason"] = str(e)
                cell["notes"] = sorted(set(notes))
                continue
            measured, added, fitted_in, _, _, chosen = _trace_provenance_refs(sid, refs, records, sound)
            comp, printed = (cr.computed_value, pv.printed_values) if pv.is_table else ([cr.computed_value], [pv.printed])
            inside = [_inside(y, p) for y, p in zip(comp, printed)] if isinstance(comp, list) and len(comp) == len(printed) else None
            took_what = [f"{s} = {t}" for s, t in sorted(cell["set"].items())]
            took_what += [f"{sweep} over the observation's {index_c}"] if sweep else []
            took_what += [f"its curve read at the observation's {index_c}"] if cell["over"] else []
            cell.update({
                "status": OWN_INPUTS if own else CHECKED,
                "reason": (f"it takes none of the observation's conditions: run at the inputs of its own run {base.id}"
                           + ("" if m.role.value == "model" else f"; its record declares it a {m.role.value}, not a model of the observation")
                           if own else f"run at the observation's conditions: {'; '.join(took_what)}" if took_what
                           else f"the observation states no conditions; run at the inputs of its own run {base.id}"),
                "notes": sorted(set(notes)), "purpose": purpose.value, "fitted_to": fitted, "verdict": cr.verdict,
                "verdict_note": cr.verdict_note, "computed_value": cr.computed_value, "printed_text": cr.printed_text,
                "difference": cr.difference, "miss": cr.miss, "per_value": cr.per_value,
                "inside_printed_interval": inside if pv.is_table or inside is None else inside[0],
                "dof": {"n_measured_inputs": len(measured), "n_added_inputs": len(added),
                        "n_fitted_or_tuned_inputs": len(fitted_in), "n_chosen_inputs": len(chosen)}})
    out["models"].sort()
    out["cells"].sort(key=lambda c: (c["observation"], c["model"], c["output"]))
    out["missing"].sort(key=lambda x: x["observation"])
    n = len(observations)
    out["coverage"] = {gid: f"{len({c['observation'] for c in out['cells'] if c['model'] == gid and c['status'] == CHECKED})} of {n}"
                       for gid in out["models"]}
    return out


def _numbers(c: dict) -> str:
    rel = (c.get("miss") or {}).get("relative", (c.get("miss") or {}).get("max_relative"))
    size = f", miss {abs(rel) * 100:.3g}%" if isinstance(rel, (int, float)) else ""
    inside = c["inside_printed_interval"]
    marks = [x for x in (inside if isinstance(inside, list) else [inside]) if x is not None]
    band = f", {sum(marks)} of {len(marks)} inside the printed interval" if marks else ""
    return f"{size}{band}  computed {c['computed_value']} printed {c['printed_text']}"


def render_matrix(m: dict) -> str:
    """The matrix as text: the predictions, the cells that are not comparable with the reason, and, apart,
    the models run at their own inputs."""
    lines = [f"{m.get('title') or m.get('question')}", f"({m['label']})"]
    for k, v in (m.get("within") or {}).items():
        lines.append(f"(the question takes two values of {k} as the same within {v})")

    def name(c):
        return f"{c['model'] + '.' + c['output']:<40} on {c['observation']:<28}"

    def extra(c):
        return [f"    caveat: {x}" for x in c["caveats"]] + [f"    {x}" for x in c["notes"]]

    by = {s: [c for c in m["cells"] if c["status"] == s] for s in (CHECKED, NOT_COMPARABLE, OWN_INPUTS)}
    lines += ["", f"Predictions: each model run at the observation's own conditions ({len(by[CHECKED])})"]
    for c in by[CHECKED]:
        fit = " [fit quality: fitted to it]" if c["fitted_to"] else ""
        lines += [f"{name(c)} {c['verdict']}{fit}{_numbers(c)}", f"    {c['reason']}", *extra(c)]
    lines += ["", f"Not comparable: the model could not be put at the observation's conditions ({len(by[NOT_COMPARABLE])})"]
    for c in by[NOT_COMPARABLE]:
        lines += [f"{name(c)} {c['reason']}", *extra(c)]
    lines += ["", f"Run at the model's own inputs: not predictions of the observation ({len(by[OWN_INPUTS])})"]
    for c in by[OWN_INPUTS]:
        lines += [f"{name(c)} no verdict{_numbers(c)}", f"    {c['reason']}", *extra(c)]
    lines.append("")
    for gid, cov in m["coverage"].items():
        lines.append(f"coverage {gid}: {cov} observations")
    for x in m["missing"]:
        lines.append(f"missing: {x['observation']}: {x['why']}")
    return "\n".join(lines)
