"""The Synthesis (04-synthesis.md): the whole graph read as a review.

Holds, for every sound record: verdicts; cross-paper checks wherever a
verified same-as relation lets one paper's model run on another's inputs;
checks of cited values (which need no relation); findings; implications;
and references ranked by how much they would settle.

Everything is recomputed from the records every time and sorted, so the
result never depends on the order papers were added (principle 11).
"""

from __future__ import annotations

import signal
import threading
from contextlib import contextmanager
from dataclasses import replace
from itertools import combinations, product
from pathlib import Path
from typing import Any

import networkx as nx
import sympy as sp

from . import precision as P
from . import units as U
from .atlas import families as compute_families
from .atlas import test_relation
from .engine import Builder, BuildError, RecordBuild, Value, _convert_se, _index_mismatch, execute, parse_tolerance
from .engine import save_readings as _save_readings
from .pipelines import PipelineError, execute_pipeline, resolve_external_value
from .schema import Comparison, ComparisonPurpose, ContrastTarget, ModelRole, Origin, Provenance, Run
from .store import LoadedRecord, RecordLoadError, load_record, model_by_id
from .validate import validate


def g(sid: str, local: str) -> str:
    return f"{sid}/{local}"


def _datum(lr: LoadedRecord, did: str):
    return next((d for d in lr.record.data if d.id == did), None)


# --------------------------------------------------------------------------


def _load(root: Path) -> tuple[dict[str, LoadedRecord], dict[str, dict]]:
    records, papers = {}, {}
    for d in sorted(p for p in Path(root).iterdir() if p.is_dir() and (p / "source.yaml").exists()):
        try:
            lr = load_record(d)
        except RecordLoadError as e:
            papers[d.name] = {"id": d.name, "sound": False, "errors": [str(e)], "warnings": []}
            continue
        records[lr.id] = lr
    return records, papers


def _purpose_suffix(variant, cr) -> str:
    """How a comparison is reported apart from the paper's own results (DECISIONS, Corrected variants; Scaling
    laws and reconstructed models): computed by a corrected variant, through a scaling law printed without its
    prefactor, or through a model the reader built."""
    s = ", corrected" if variant else ""
    if cr is not None and cr.prefactor_model:
        s += ", prefactor unknown"
    if cr is not None and cr.reader_model:
        s += ", reader's model"
    return s


def _paper_summary(lr: LoadedRecord, b: RecordBuild, rep) -> dict:
    rec = lr.record
    verdicts = []
    models_by_id = {m.id: m for m in rec.models}
    run_model = {r.id: r.model for r in rec.runs}
    for c in rec.comparisons:
        if b is None:  # not sound: nothing was built
            break
        cr = b.comparisons.get(c.id)
        pd = _datum(lr, c.printed)
        # a comparison computed by a corrected variant is reported apart from the paper as printed
        cval = b.values.get(c.computed)
        vm = models_by_id.get(run_model.get(cval.run)) if cval is not None and cval.run else None
        variant = None
        if vm is not None and vm.variant_of:
            variant = {"model": vm.id, "of": vm.variant_of,
                       "corrections": [cx.model_dump() for cx in vm.corrections]}
        verdicts.append({
            "comparison": c.id, "purpose": c.purpose.value + _purpose_suffix(variant, cr), "variant": variant,
            "computed": c.computed, "printed": c.printed,
            "verdict": cr.verdict if cr and cr.ok else None, "error": None if cr is None or cr.ok else cr.error,
            "computed_value": cr.computed_value if cr else None, "printed_text": cr.printed_text if cr else None,
            "per_value": cr.per_value if cr else None, "computed_se": cr.computed_se if cr else None,
            "input_rounding": cr.input_rounding if cr else None,
            "prefactor_model": cr.prefactor_model if cr else None, "implied_prefactor": cr.implied_prefactor if cr else None,
            "prefactor_note": cr.prefactor_note if cr else None, "reader_model": cr.reader_model if cr else None,
            "dof": cr.dof if cr else None, "alignment": cr.alignment if cr else None,
            "fit": cr.fit if cr else None, "category": cr.category if cr else None,
            "page": pd.citation.page if pd else None, "quote": pd.citation.quote if pd else None,
        })
    compared = {c.printed for c in rec.comparisons}
    cannot = []
    for d in rec.data:
        if d.origin.value in ("predicted", "derived") and d.id not in compared:
            cannot.append({"datum": d.id, "why": "printed result never compared with a run"})
    for m in rec.models:
        if not m.runnable:
            cannot.append({"model": m.id, "why": f"model cannot be run: {m.not_runnable_reason}"})
    for v in verdicts:
        if v["verdict"] == "no verdict":
            cannot.append({"comparison": v["comparison"], "why": "printed without a precision"})
        if v["error"]:
            cannot.append({"comparison": v["comparison"], "why": v["error"]})
    tally = {"reproduced": 0, "close": 0, "not reproduced": 0, "no verdict": 0, "error": 0}
    by_purpose: dict[str, dict[str, int]] = {}
    for v in verdicts:
        if v["purpose"] == "reproduction":
            tally[v["verdict"] or "error"] += 1
        t = by_purpose.setdefault(v["purpose"], {"reproduced": 0, "close": 0, "not reproduced": 0, "no verdict": 0, "error": 0})
        t[v["verdict"] or "error"] += 1
    variants: dict[str, dict] = {}
    for v in verdicts:
        if v["variant"]:
            e = variants.setdefault(v["variant"]["model"], {"of": v["variant"]["of"], "corrections": v["variant"]["corrections"],
                                                            "tally": {"reproduced": 0, "close": 0, "not reproduced": 0,
                                                                      "no verdict": 0, "error": 0}})
            e["tally"][v["verdict"] or "error"] += 1
    data = {d.id: {"printed": d.printed if d.printed is not None else d.table.values if d.table is not None
                   else f"read from figure {d.figure}", "unit": d.unit,
                   "scale": d.scale, "quantity": d.quantity, "origin": d.origin.value, "page": d.citation.page,
                   "quote": d.citation.quote, "from_source": d.from_source} for d in rec.data}
    figure_data: dict[str, set[str]] = {}
    for d in rec.data:
        if d.figure is not None:
            figure_data.setdefault(d.figure, set()).add(d.id)
    added = {a.id: {"printed": a.printed, "unit": a.unit, "basis": a.basis, "alternatives": a.alternatives}
             for a in rec.added}
    models = {m.id: {"name": m.name, "equation": m.equation, "page": m.stated.page, "runnable": m.runnable,
                  "role": m.role.value} for m in rec.models}
    return {
        "tally": tally, "tally_by_purpose": dict(sorted(by_purpose.items())), "data": data, "added": added, "models": models,
        "variants": dict(sorted(variants.items())),
        "id": rec.source.id, "kind": rec.source.kind.value, "title": rec.source.title, "authors": rec.source.authors,
        "year": rec.source.year, "venue": rec.source.venue,
        "reader": rec.source.reader.model_dump(), "digest": b.digest if b else None,
        "sound": rep.sound and not (b and b.problems), "errors": rep.errors + (b.problems if b else []),
        "warnings": rep.warnings, "verdicts": verdicts, "cannot_check": cannot,
        "refinements": list(b.refinements.values()) if b else [], "alternatives": b.alternatives if b else [],
        "figures": [{**{k: f.get(k) for k in ("id", "where", "what", "page", "readings", "skew_deg", "residual_px",
                                              "errors", "notes", "overlay")},
                     "used_by": [{"comparison": v["comparison"], "purpose": v["purpose"], "verdict": v["verdict"],
                                  "per_value": v["per_value"]}
                                 for v in verdicts if v["printed"] in figure_data.get(f["id"], ())]}
                    for f in (b.figures.values() if b else [])],
        "counts": {
            "data": len(rec.data), "added": len(rec.added), "models": len(rec.models), "runs": len(rec.runs),
            "comparisons": len(rec.comparisons), "questions": len(rec.questions), "references": len(rec.references),
        },
        "questions": [q.model_dump(mode="json") for q in rec.questions],
    }


# --------------------------------------------------------------------------
# Cited values
# --------------------------------------------------------------------------


def _from_source(lr: LoadedRecord, d) -> str | None:
    """The work a datum says it comes from, in data.yaml or in a later link in cited.yaml."""
    link = next((c for c in lr.record.cited if c.datum == d.id), None)
    return d.from_source or (link.from_source if link else None)


def _cited_record(lr: LoadedRecord, d) -> str:
    """The record a datum says it comes from: readers name the cited work by its reference id,
    and the reference says which record it is."""
    refs = {r.id: r.source for r in lr.record.references if r.source}
    src = _from_source(lr, d)
    return refs.get(src, src)


def _cited_link(lr: LoadedRecord, d):
    return next((c for c in lr.record.cited if c.datum == d.id), None)


def _cited_from(lr: LoadedRecord, d) -> str | None:
    """Which value of the cited record a datum is: from data.yaml, or named later in cited.yaml."""
    link = _cited_link(lr, d)
    return d.from_datum or (link.from_datum if link else None)


def _cited_values(records: dict[str, LoadedRecord], sound: set[str], builds: dict | None = None) -> list[dict]:
    out = []
    for sid in sorted(sound):
        lr = records[sid]
        for d in lr.record.data:
            from_source = _from_source(lr, d)
            if not from_source:
                continue
            src = _cited_record(lr, d)
            from_datum = _cited_from(lr, d)
            row = {"datum": g(sid, d.id), "from_source": from_source, "from_datum": from_datum,
                   "printed": d.printed, "page": d.citation.page}
            if src != from_source:
                row["cited_record"] = src
            if src not in records or src not in sound:
                row["status"] = "cited source not in the record"
            elif not from_datum:
                row["status"] = "cannot be checked: the record does not say which value in the cited source"
            else:
                cited = _datum(records[src], from_datum)
                if cited is None:
                    row["status"] = f"cited datum {from_datum!r} not found in {src}"
                elif d.printed is None or cited.printed is None:
                    row.update(_cited_table(lr, d, (builds or {}).get(sid), (builds or {}).get(src), from_datum, src, sid))
                else:
                    try:
                        mine = P.parse(d.printed).value
                        theirs = P.parse(cited.printed)
                        y = U.convert(mine, d.unit, cited.unit, d.scale, cited.scale)
                        link = _cited_link(lr, d)
                        if link and link.negated:  # a stated sign convention, applied and shown
                            y = -y
                            row["convention"] = f"opposite sign, as stated in cited.yaml: {link.evidence}"
                        row.update(status="checked", cited_printed=cited.printed, value_in_cited_units=y,
                                   verdict=P.verdict(y, theirs).value,
                                   correspondence=f"{g(sid, d.quantity)} ↔ {g(src, cited.quantity)}")
                    except (P.PrintedError, U.UnitError) as e:
                        row["status"] = f"cannot be checked: {e}"
            out.append(row)
    return sorted(out, key=lambda r: r["datum"])


def _cited_table(lr, d, mine_b, theirs_b, from_datum: str, src: str, sid: str) -> dict:
    """A table (a printed table, or a curve read from a figure) said to come from another source:
    the cited source's value at each shared x is judged against this datum's own precision (the
    printed digits, or a reading's interval), so a reading is checked against the data it shows."""
    if mine_b is None or theirs_b is None:
        return {"status": "cannot be checked: a record was not built"}
    mv, cv = mine_b.values.get(d.id), theirs_b.values.get(from_datum)
    if mv is None or cv is None or not mv.is_table or not cv.is_table:
        return {"status": "cannot be checked: a table can only be compared with a table"}
    if mv.index_quantity != cv.index_quantity:
        return {"status": f"cannot be checked: indexed by {mv.index_quantity!r} and {cv.index_quantity!r}"}
    link = _cited_link(lr, d)
    sign = -1.0 if link and link.negated else 1.0
    try:
        cx = [None if x is None else U.convert(x, cv.index_unit, mv.index_unit) for x in cv.index]
        per, theirs = [], []
        for x, pp in zip(mv.index, mv.printed_values):
            j = next((k for k, y in enumerate(cx) if x is not None and y is not None
                      and abs(x - y) <= 1e-9 * max(abs(x), abs(y), 1e-300)), None)
            yv = None if j is None or cv.values[j] is None else sign * U.convert(cv.values[j], cv.unit, mv.unit, cv.scale, mv.scale)
            theirs.append(yv)
            per.append(P.Verdict.no_verdict.value if yv is None or pp is None else P.verdict(yv, pp).value)
    except U.UnitError as e:
        return {"status": f"cannot be checked: {e}"}
    if all(v == P.Verdict.no_verdict.value for v in per):
        return {"status": "cannot be checked: no x value in common"}
    row = {"status": "checked", "per_value": per, "cited_values_here": theirs,
           "verdict": P.combine([P.Verdict(v) for v in per]).value,
           "cited_printed": f"{sum(v != P.Verdict.no_verdict.value for v in per)} values of {src}/{from_datum}",
           "correspondence": f"{g(sid, d.quantity)} ↔ {g(src, cv.quantity)}"}
    if sign < 0:
        row["convention"] = f"opposite sign, as stated in cited.yaml: {link.evidence}"
    return row


# --------------------------------------------------------------------------
# Cross-paper checks
# --------------------------------------------------------------------------


SOLVE_SECONDS = 30  # time allowed to invert one relation's mapping for a cross-paper check


class SolveTooSlow(Exception):
    """Inverting a mapping took longer than SOLVE_SECONDS: the check is reported as not checked."""


@contextmanager
def _deadline(seconds: float):
    """Raise SolveTooSlow after `seconds` of wall time. Only in the main thread (signals); elsewhere no limit."""
    if threading.current_thread() is not threading.main_thread():
        yield
        return

    def stop(*_):
        raise SolveTooSlow(f"inverting the mapping took longer than {seconds:g} s")

    old = signal.signal(signal.SIGALRM, stop)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def _solve_inputs(rel, ma, mb, b_vals: dict[str, float], a_own: dict[str, float] | None):
    """Find a's inputs from b's values through the mapping. Inputs the
    mapping leaves free are taken from a's own run, labelled as added.
    Raises SolveTooSlow when the search takes longer than SOLVE_SECONDS."""
    with _deadline(SOLVE_SECONDS):
        return _search_inputs(rel, ma, b_vals, a_own)


def _peel_triangular(eqs: list[sp.Eq], sym_to_name: dict[sp.Symbol, str]) -> tuple[bool, dict[str, float], list[sp.Eq]]:
    """Iteratively solve 1-variable equations and check constant equations before multivariate sp.solve.

    Returns (consistent, known_vals, remaining_eqs).
    """
    known: dict[str, float] = {}
    rem = list(eqs)
    changed = True
    while changed and rem:
        changed = False
        next_rem: list[sp.Eq] = []
        for e in rem:
            if e is sp.S.true:
                changed = True
                continue
            if e is sp.S.false:
                return False, {}, []
            if not e.free_symbols:
                try:
                    lv = complex(e.lhs.evalf())
                    rv = complex(e.rhs.evalf())
                except Exception:  # noqa: BLE001
                    next_rem.append(e)
                    continue
                if abs(lv - rv) > 1e-6 * max(1.0, abs(lv), abs(rv)):
                    return False, {}, []
                changed = True
            else:
                next_rem.append(e)
        rem = next_rem
        if not rem:
            break
        for idx, e in enumerate(rem):
            fset = e.free_symbols
            if len(fset) != 1:
                continue
            sym = next(iter(fset))
            if sym not in sym_to_name:
                continue
            all_numeric = True
            pos_roots: list[float] = []
            if e.lhs == sym and not e.rhs.free_symbols:
                c = complex(e.rhs.evalf())
                if abs(c.imag) <= 1e-12 * max(1.0, abs(c.real)) and c.real > 0:
                    pos_roots.append(float(c.real))
            else:
                try:
                    sol = sp.solve([e], [sym], dict=True, check=False, simplify=False)
                except SolveTooSlow:
                    raise
                except Exception:  # noqa: BLE001
                    continue
                for s in sol:
                    if not isinstance(s, dict) or sym not in s:
                        all_numeric = False
                        break
                    v = s[sym]
                    if not getattr(v, "is_number", False):
                        all_numeric = False
                        break
                    c = complex(v.evalf())
                    if abs(c.imag) <= 1e-12 * max(1.0, abs(c.real)) and c.real > 0:
                        pos_roots.append(float(c.real))
            if not all_numeric:
                continue
            if not pos_roots:
                return False, {}, []
            if len(pos_roots) == 1:
                val = pos_roots[0]
                known[sym_to_name[sym]] = val
                sub = {sym: sp.Float(val)}
                rem = [eq.subs(sub) for j, eq in enumerate(rem) if j != idx]
                changed = True
                break
    return True, known, rem


def _search_inputs(rel, ma, b_vals: dict[str, float], a_own: dict[str, float] | None):
    syms = {n: sp.Symbol(n, positive=True) for n in ma.inputs}
    eqs = []
    for bs, expr in rel.mapping.items():
        if bs in b_vals:
            eqs.append(sp.Eq(sp.sympify(expr, locals=syms), sp.nsimplify(b_vals[bs], rational=False)))
    names = list(ma.inputs)
    consistent, peeled, eqs = _peel_triangular(eqs, {sym: n for n, sym in syms.items()})
    if not consistent:
        return None, None
    if not eqs:
        free = [n for n in names if n not in peeled]
        if free and (a_own is None or any(n not in a_own for n in free)):
            return None, None
        vals = dict(peeled)
        for n in free:
            vals[n] = a_own[n]
        return vals, free
    eq_free_syms = set().union(*(e.free_symbols for e in eqs))
    solvable = [n for n in names if n not in peeled and syms[n] in eq_free_syms]
    fixed_free = [n for n in names if n not in peeled and syms[n] not in eq_free_syms]
    if fixed_free and (a_own is None or any(n not in a_own for n in fixed_free)):
        return None, None
    k_exact = min(len(solvable), len(eqs))
    k_order = list(range(k_exact, 0, -1))
    if len(solvable) <= 6:
        k_order += list(range(len(solvable), k_exact, -1))
    for k in k_order:
        for subset in combinations(solvable, k):
            free = [n for n in names if n not in peeled and n not in subset]
            if free and (a_own is None or any(n not in a_own for n in free)):
                continue
            sub = {syms[n]: a_own[n] for n in free} if free else {}
            try:
                # no symbolic re-check of each solution (check, simplify): it can take hours on a
                # transcendental mapping; every solution is checked below as a positive number instead
                sol = sp.solve([e.subs(sub) for e in eqs], [syms[n] for n in subset], dict=True,
                               check=False, simplify=False)
            except SolveTooSlow:
                raise
            except Exception:  # noqa: BLE001
                continue
            for s in sol:
                vals = {}
                ok = True
                for n in subset:
                    if syms[n] not in s:
                        ok = False
                        break
                    v = s[syms[n]]
                    if not v.is_number:
                        ok = False
                        break
                    c = complex(v.evalf())
                    if abs(c.imag) > 1e-12 * max(1.0, abs(c.real)):  # a complex root: not an input
                        ok = False
                        break
                    vals[n] = c.real
                if ok and all(v > 0 for v in vals.values()):
                    vals.update(peeled)
                    for n in free:
                        vals[n] = a_own[n]
                    return vals, free
    return None, None


def _comparisons_on(lr: LoadedRecord, out_id: str | None) -> list:
    return [c for c in lr.record.comparisons if c.computed == out_id]


def _own_verdict(builds: dict, sid: str, cid: str) -> str | None:
    cr = builds[sid][2].get(cid)
    return cr.verdict if cr and cr.ok else None


def _correspondences(rel, sa: str, ma, sb: str, mb) -> list[str]:
    """Every pairing of quantities a cross-paper run relies on: listed, never merged."""
    pairs = []
    syms = {n: sp.Symbol(n) for n in ma.inputs}  # an input named gamma is the input, not the function
    for bs, expr in sorted(rel.mapping.items()):
        if bs not in mb.inputs:
            continue
        for asym in sorted(s.name for s in sp.sympify(expr, locals=syms).free_symbols):
            if asym in ma.inputs:
                pairs.append(f"{g(sb, mb.inputs[bs].quantity)} ↔ {g(sa, ma.inputs[asym].quantity)}")
    return sorted(set(pairs))


def _cross_checks(records, sound, rel_results, rels, evaluated, cache_dir=None) -> list[dict]:
    out = []
    for key in sorted(rel_results):
        res = rel_results[key]
        rel, rsrc = rels[key]
        if not (res.kind == "same_as" and res.status == "verified" and not res.too_plain):
            continue
        sa, ma_id = rel.a.split("/", 1)
        sb, mb_id = rel.b.split("/", 1)
        if sa not in sound or sb not in sound:
            continue
        la, lb = records[sa], records[sb]
        ma, mb = model_by_id(la, ma_id), model_by_id(lb, mb_id)
        if any(p.curve for m in (ma, mb) for p in (*m.inputs.values(), *m.outputs.values())):
            continue  # a relation of curve models is never verified (atlas), so never carried across
        if rel.output_map:
            (bo, ao), = rel.output_map.items()
        else:
            ao, bo = next(iter(ma.outputs)), next(iter(mb.outputs))
        builds = {sa: evaluated[sa], sb: evaluated[sb]}  # each record is evaluated once, in the build

        a_runs = sorted((r for r in la.record.runs if r.model == ma_id and not r.sweep), key=lambda r: r.id)
        a_own = None
        a_own_run = None
        for r in a_runs:
            rr = builds[sa][1].get(r.id)
            if rr and rr.ok:
                a_own, a_own_run = rr.inputs, r.id
                break

        # (1) a's model on b's inputs, against b's printed results
        for r in sorted(lb.record.runs, key=lambda r: r.id):
            if r.model != mb_id:
                continue
            rr = builds[sb][1].get(r.id)
            base = {"relation": g(rsrc, rel.id), "model": rel.a, "on_inputs_of": sb, "run": g(sb, r.id)}
            if r.sweep:
                out.append({**base, "status": "not checked: curves are not yet carried across papers"})
                continue
            if not rr or not rr.ok:
                continue
            try:
                vals, free = _solve_inputs(rel, ma, mb, rr.inputs, a_own)
            except SolveTooSlow as e:
                out.append({**base, "status": f"not checked: {e}"})
                continue
            if vals is None:
                out.append({**base, "status": "not checked: the mapping cannot be inverted for these inputs"})
                continue
            try:
                y = execute(la.model_code[ma_id], [{"inputs": vals, "settings": dict(ma.settings)}],
                            cache_dir=cache_dir,
                            source=la.source_file() if ma.software else None,
                            source_version=la.record.source.version)[0][ao]
            except (BuildError, KeyError) as e:
                out.append({**base, "status": f"not checked: {e}"})
                continue
            if y is None:
                out.append({**base, "status": f"not checked: {rel.a} gives no value on these inputs"})
                continue
            out_id = rr.outputs.get(bo)
            for c in _comparisons_on(lb, out_id):
                pd = _datum(lb, c.printed)
                if pd is None or pd.printed is None:
                    continue
                pp = P.parse(pd.printed)
                yv = U.convert(y, ma.outputs[ao].unit, pd.unit, ma.outputs[ao].scale, pd.scale)
                out.append({**base, "status": "checked", "printed": g(sb, c.printed), "printed_text": pd.printed,
                            "computed_value": yv, "verdict": P.verdict(yv, pp).value,
                            "own_verdict": _own_verdict(builds, sb, c.id), "own_comparison": g(sb, c.id),
                            "correspondences": _correspondences(rel, sa, ma, sb, mb),
                            "added": [f"{n} = {vals[n]:.6g} taken from {g(sa, a_own_run)}: {sb} does not state it"
                                      for n in sorted(free)]})

        # (2) b's model on a's inputs, against a's printed results
        syms = {n: sp.Symbol(n, positive=True) for n in ma.inputs}
        funcs = {bs: sp.lambdify([syms[n] for n in ma.inputs], sp.sympify(e, locals=syms), "math")
                 for bs, e in rel.mapping.items()}
        for r in sorted(a_runs, key=lambda r: r.id):
            rr = builds[sa][1].get(r.id)
            if not rr or not rr.ok:
                continue
            base = {"relation": g(rsrc, rel.id), "model": rel.b, "on_inputs_of": sa, "run": g(sa, r.id)}
            try:
                b_in = {bs: f(*[rr.inputs[n] for n in ma.inputs]) for bs, f in funcs.items() if bs in mb.inputs}
            except (ArithmeticError, ValueError, TypeError) as e:
                out.append({**base, "status": f"not checked: the mapping cannot be evaluated on these inputs ({e})"})
                continue
            try:
                y = execute(lb.model_code[mb_id], [{"inputs": b_in, "settings": dict(mb.settings)}],
                            cache_dir=cache_dir,
                            source=lb.source_file() if mb.software else None,
                            source_version=lb.record.source.version)[0][bo]
            except (BuildError, KeyError) as e:
                out.append({**base, "status": f"not checked: {e}"})
                continue
            if y is None:
                out.append({**base, "status": f"not checked: {rel.b} gives no value on these inputs"})
                continue
            out_id = rr.outputs.get(ao)
            for c in _comparisons_on(la, out_id):
                pd = _datum(la, c.printed)
                if pd is None or pd.printed is None:
                    continue
                pp = P.parse(pd.printed)
                yv = U.convert(y, mb.outputs[bo].unit, pd.unit, mb.outputs[bo].scale, pd.scale)
                out.append({**base, "status": "checked", "printed": g(sa, c.printed), "printed_text": pd.printed,
                            "computed_value": yv, "verdict": P.verdict(yv, pp).value,
                            "own_verdict": _own_verdict(builds, sa, c.id), "own_comparison": g(sa, c.id),
                            "correspondences": _correspondences(rel, sa, ma, sb, mb),
                            "added": [f"{vid} is added in {sa}" for vid in rr.added_inputs]})
    return sorted(out, key=lambda x: (x["relation"], x["model"], x["run"], x.get("printed", "")))


# --------------------------------------------------------------------------
# The graph, for implications
# --------------------------------------------------------------------------


def _is_contrast(v) -> bool:
    return (
        v.baseline is not None
        or v.perturbed is not None
        or bool(v.baseline_settings)
        or bool(v.perturbed_settings)
        or v.operator is not None
    )


def _validation_targets(v) -> list[ContrastTarget]:
    if v.targets:
        return list(v.targets)
    return [ContrastTarget(
        output=v.output or "",
        operator=v.operator,
        against=v.against,
        baseline_against=v.baseline_against,
        perturbed_against=v.perturbed_against,
        expected_sign=v.expected_sign,
        tolerance=v.tolerance,
        align_x=v.align_x,
    )]


def _validation_refs(v) -> tuple[str | None, str | None, list[str]]:
    """Return (primary_against_label, primary_against_record, sorted_external_records)."""
    ext_recs: set[str] = set()
    primary: str | None = None
    for t in _validation_targets(v):
        for ref in (t.against, t.baseline_against, t.perturbed_against):
            if ref and "/" in ref:
                ext_recs.add(ref.split("/", 1)[0])
        if primary is None:
            if t.against:
                primary = t.against
            elif t.baseline_against and t.perturbed_against:
                primary = f"{t.baseline_against} -> {t.perturbed_against}"
            elif t.expected_sign:
                primary = f"sign({t.expected_sign})"
    recs = sorted(ext_recs)
    first_rec = recs[0] if recs else None
    if v.against and "/" in v.against:
        first_rec = v.against.split("/", 1)[0]
    return primary, first_rec, recs


def _convert_printed_linear(p: P.Printed | None, from_unit: str, to_unit: str, from_scale: str) -> P.Printed | None:
    if p is None:
        return None
    val = U.convert(p.value, from_unit, to_unit, from_scale, "linear")
    if not p.has_precision:
        return P.Printed(p.text, val, None, None, "none")
    lo = U.convert(p.lo, from_unit, to_unit, from_scale, "linear")
    hi = U.convert(p.hi, from_unit, to_unit, from_scale, "linear")
    return P.Printed(p.text, val, min(lo, hi), max(lo, hi), p.how)


def _split_cond_map(mapping: dict | None, model_inputs: set[str], model_settings: set[str]) -> tuple[dict[str, str], dict]:
    ins: dict[str, str] = {}
    sets: dict = {}
    for k, val in (mapping or {}).items():
        if k in model_inputs:
            if not isinstance(val, str):
                raise _Unchecked(f"input {k!r} must name a datum or added id")
            ins[k] = val
        elif k in model_settings:
            sets[k] = val
        else:
            raise _Unchecked(f"key {k!r} is neither an input nor a setting of the model")
    return ins, sets


def _resolve_dimensionless_external(ctx, key: str) -> Value:
    sid, v, vals, notes, sound, evaluated, overrides, records = ctx
    if "/" not in key:
        raise _Unchecked(f"{key!r} must name a datum of another record as '<record>/<datum>'")
    rid = key.split("/", 1)[0]
    try:
        ext, _canon = resolve_external_value(records, sound, evaluated, key, overrides)
    except PipelineError as e:
        raise _Unchecked(str(e)) from None
    if not U.same_dimension(ext.unit, "dimensionless"):
        raise _Unchecked(f"dimensionless contrast target required, but {key} has unit {ext.unit!r}")
    mapped = v.quantities.get(f"{rid}/{ext.quantity}")
    if mapped:
        notes.append(f"{rid}/{ext.quantity} = {sid}/{mapped}")
    vals[key] = replace(ext, id=key)
    return vals[key]


def _eval_contrast_target(ctx, v, op: str, tgt: ContrastTarget, out_b: Value, out_p: Value, vals: dict[str, Value]) -> dict:
    """Evaluate one output target of a paired contrast (scalar or curve)."""
    if out_b.is_table != out_p.is_table:
        raise _Unchecked(f"output {tgt.output!r}: baseline and perturbed shapes differ")
    is_pred = v.purpose == ComparisonPurpose.prediction

    def _to_linear_val(val: float | None, se: float | None, vobj: Value, target_unit: str):
        if val is None:
            return None, None
        lin = U.convert(val, vobj.unit, target_unit, vobj.scale, "linear")
        lse = _convert_se(val, se, vobj, replace(vobj, unit=target_unit, scale="linear")) if se else 0.0
        return lin, lse or 0.0

    # ---- Curve contrast (point-by-point on shared x grid) ----
    if out_b.is_table:
        mismatch = _index_mismatch(out_b, out_p)
        if mismatch:
            raise _Unchecked(mismatch)
        if len(out_b.values) != len(out_p.values):
            raise _Unchecked("baseline and perturbed curve lengths differ")
        target_unit = out_b.unit
        emp_ps: list[P.Printed | None] | None = None
        if not is_pred and tgt.baseline_against and tgt.perturbed_against:
            eb = vals[_external(ctx, tgt.baseline_against, out_b.quantity)]
            ep = vals[_external(ctx, tgt.perturbed_against, out_b.quantity)]
            if not eb.is_table or not ep.is_table or len(eb.values) != len(ep.values) or len(eb.values) != len(out_b.values):
                raise _Unchecked("empirical contrast curves must match the model curve length")
            target_unit = eb.unit
            emp_ps = []
            for pb0, pp0 in zip(eb.printed_values, ep.printed_values):
                if pb0 is None or pp0 is None:
                    emp_ps.append(None)
                    continue
                pb = _convert_printed_linear(pb0, eb.unit, target_unit, eb.scale)
                pp = _convert_printed_linear(pp0, ep.unit, target_unit, ep.scale)
                cp, err = P.contrast_printed(pb, pp, op)
                if err:
                    raise _Unchecked(err)
                emp_ps.append(cp)
        elif not is_pred and tgt.against:
            ext = (_resolve_dimensionless_external(ctx, tgt.against)
                   if op in ("ratio", "relative_change")
                   else vals[_external(ctx, tgt.against, out_b.quantity)])
            if not ext.is_table or len(ext.values) != len(out_b.values):
                raise _Unchecked("printed contrast target must be a curve of the same length")
            if op not in ("ratio", "relative_change"):
                target_unit = ext.unit
            emp_ps = [
                None if p0 is None else _convert_printed_linear(
                    p0, ext.unit, "dimensionless" if op in ("ratio", "relative_change") else target_unit, ext.scale
                )
                for p0 in ext.printed_values
            ]
        b_ses = out_b.ses or [None] * len(out_b.values)
        p_ses = out_p.ses or [None] * len(out_p.values)
        cvals, cses, csgn_list, per, diffs, ptexts = [], [], [], [], [], []
        for i, (vb0, vp0, sb0, sp0) in enumerate(zip(out_b.values, out_p.values, b_ses, p_ses)):
            mb, sb = _to_linear_val(vb0, sb0, out_b, target_unit)
            mp, sp_ = _to_linear_val(vp0, sp0, out_p, target_unit)
            cv_, cse_, csgn_, err = P.compute_contrast_scalar(mb, mp, op, sb or 0.0, sp_ or 0.0)
            if err:
                raise _Unchecked(err)
            cvals.append(cv_)
            cses.append(cse_)
            csgn_list.append(csgn_)
            if is_pred:
                per.append("prediction")
                diffs.append(None)
                ptexts.append(None)
            elif emp_ps is not None:
                ep_i = emp_ps[i]
                ptexts.append(ep_i.text if ep_i else None)
                if op == "sign":
                    exp_s = tgt.expected_sign or P.empirical_sign(ep_i)
                    per.append(P.verdict_sign(csgn_, exp_s).value)
                    diffs.append(None)
                elif ep_i is None:
                    per.append(P.Verdict.no_verdict.value)
                    diffs.append(None)
                else:
                    per.append(P.verdict(cv_, ep_i, se=cse_ or 0.0).value)
                    diffs.append(None if cv_ is None else cv_ - ep_i.value)
            elif tgt.expected_sign is not None:
                ptexts.append(tgt.expected_sign)
                per.append(P.verdict_sign(csgn_, tgt.expected_sign).value)
                diffs.append(None)
            else:
                raise _Unchecked(f"output {tgt.output!r}: no target specified for contrast")
        overall = "prediction" if is_pred else P.combine([P.Verdict(x) for x in per]).value
        return {
            "output": tgt.output, "operator": op, "verdict": overall, "per_value": per,
            "computed_value": cvals, "computed_se": cses if any(cses) else None,
            "computed_sign": csgn_list, "printed_text": ptexts if any(ptexts) else None,
            "difference": diffs if any(d is not None for d in diffs) else None,
            "baseline_value": list(out_b.values), "perturbed_value": list(out_p.values),
        }

    # ---- Scalar contrast ----
    target_unit = out_b.unit
    emp_p: P.Printed | None = None
    ext_unit = "dimensionless"
    if not is_pred:
        if tgt.baseline_against and tgt.perturbed_against:
            eb = vals[_external(ctx, tgt.baseline_against, out_b.quantity)]
            ep = vals[_external(ctx, tgt.perturbed_against, out_b.quantity)]
            if eb.is_table or ep.is_table:
                raise _Unchecked("cannot compare scalar model contrast against curve data")
            target_unit = eb.unit
            pb = _convert_printed_linear(eb.printed, eb.unit, target_unit, eb.scale)
            pp = _convert_printed_linear(ep.printed, ep.unit, target_unit, ep.scale)
            if pb is None or pp is None:
                raise _Unchecked("empirical baseline or perturbed datum has no readable value")
            emp_p, err = P.contrast_printed(pb, pp, op)
            if err:
                raise _Unchecked(err)
        elif tgt.against:
            if op in ("ratio", "relative_change"):
                ext = _resolve_dimensionless_external(ctx, tgt.against)
                ext_unit = ext.unit
                if ext.is_table or ext.printed is None:
                    raise _Unchecked(f"contrast target {tgt.against} must be a scalar datum")
                emp_p = _convert_printed_linear(ext.printed, ext.unit, ext.unit, ext.scale)
            else:
                ext = vals[_external(ctx, tgt.against, out_b.quantity)]
                if ext.is_table or ext.printed is None:
                    raise _Unchecked(f"contrast target {tgt.against} must be a scalar datum")
                target_unit = ext.unit
                emp_p = _convert_printed_linear(ext.printed, ext.unit, target_unit, ext.scale)

    mb, sb = _to_linear_val(out_b.value, out_b.se, out_b, target_unit)
    mp, sp_ = _to_linear_val(out_p.value, out_p.se, out_p, target_unit)
    cval, cse, csgn, err = P.compute_contrast_scalar(mb, mp, op, sb or 0.0, sp_ or 0.0)
    if err:
        raise _Unchecked(err)
    if not is_pred and tgt.against and op in ("ratio", "relative_change") and ext_unit != "dimensionless":
        cval = U.convert(cval, "dimensionless", ext_unit)
        if cse:
            cse = abs(U.convert(cse, "dimensionless", ext_unit))

    if is_pred:
        return {
            "output": tgt.output, "operator": op, "verdict": "prediction",
            "computed_value": cval, "computed_se": cse, "computed_sign": csgn,
            "baseline_value": mb, "perturbed_value": mp, "printed_text": None, "difference": None,
        }

    if emp_p is not None:
        if op == "sign":
            exp_s = tgt.expected_sign or P.empirical_sign(emp_p)
            verd = P.verdict_sign(csgn, exp_s).value
            return {
                "output": tgt.output, "operator": op, "verdict": verd,
                "computed_value": cval, "computed_se": cse, "computed_sign": csgn,
                "expected_sign": exp_s, "baseline_value": mb, "perturbed_value": mp,
                "printed_text": exp_s or emp_p.text, "difference": None,
            }
        verd = P.verdict(cval, emp_p, se=cse or 0.0).value
        return {
            "output": tgt.output, "operator": op, "verdict": verd,
            "computed_value": cval, "computed_se": cse, "computed_sign": csgn,
            "baseline_value": mb, "perturbed_value": mp, "printed_text": emp_p.text,
            "difference": None if cval is None else cval - emp_p.value,
        }

    # Qualitative target (expected_sign and optional explicit tolerance for invariance)
    if tgt.expected_sign is not None:
        tol_str = tgt.tolerance or v.tolerance
        if op == "invariance" and tol_str is not None:
            try:
                is_rel, tval = parse_tolerance(tol_str)
            except ValueError as e:
                raise _Unchecked(str(e)) from None
            if is_rel:
                if abs(mb) <= 1e-300:
                    raise _Unchecked("baseline output is zero; relative invariance tolerance is undefined")
                metric = (mp - mb) / mb
                metric_se = abs((cse or 0.0) / mb)
            else:
                metric = mp - mb
                metric_se = cse or 0.0
            tol_p = P.Printed(f"0 ± {tol_str}", 0.0, -tval, tval, "tolerance")
            verd = P.verdict(metric, tol_p, se=metric_se).value
            return {
                "output": tgt.output, "operator": op, "verdict": verd,
                "computed_value": metric, "computed_se": metric_se or None, "computed_sign": csgn,
                "expected_sign": tgt.expected_sign, "baseline_value": mb, "perturbed_value": mp,
                "printed_text": tol_p.text, "difference": metric,
            }
        verd = P.verdict_sign(csgn, tgt.expected_sign).value
        return {
            "output": tgt.output, "operator": op, "verdict": verd,
            "computed_value": cval, "computed_se": cse, "computed_sign": csgn,
            "expected_sign": tgt.expected_sign, "baseline_value": mb, "perturbed_value": mp,
            "printed_text": tgt.expected_sign, "difference": None,
        }

    raise _Unchecked(f"output {tgt.output!r}: no target datum or expected_sign specified")


def _apply_val_override(val: Value, text: str) -> Value:
    try:
        p = P.parse(text)
    except P.PrintedError as e:
        raise _Unchecked(f"invalid alternative {text!r}: {e}") from None
    return replace(val, value=p.value, printed=p)


def _eval_validation_once(
    sid: str,
    lr: LoadedRecord,
    v,
    records: dict[str, LoadedRecord],
    sound: set[str],
    evaluated: dict,
    cache_dir: Path | None,
    overrides: dict[str, str] | None = None,
) -> dict:
    """Evaluate a CrossValidation (model or pipeline; single-run, multi-output, paired contrast, or prediction)."""
    model = model_by_id(lr, v.model) if v.model else None
    pipe = next((p for p in lr.record.pipelines if p.id == v.pipeline), None) if v.pipeline else None
    vals = dict(evaluated[sid][0])
    for k, txt in (overrides or {}).items():
        if "/" not in k and k in vals:
            vals[k] = _apply_val_override(vals[k], txt)
    notes: list[str] = []
    if v.pipeline:
        if pipe is None:
            raise _Unchecked(f"unknown pipeline {v.pipeline}")
        expected_outputs = set(pipe.outputs)
        input_ports = dict(pipe.inputs)
        setting_names: set[str] = set()
    else:
        if model is None:
            raise _Unchecked(f"unknown model {v.model}")
        expected_outputs = set(model.outputs)
        input_ports = dict(model.inputs)
        setting_names = set(model.settings)
    targets = _validation_targets(v)
    if not targets or any(not t.output for t in targets):
        raise _Unchecked("validation needs `output` or `targets`")
    for t in targets:
        if t.output not in expected_outputs:
            who = f"pipeline {v.pipeline}" if v.pipeline else f"model {v.model}"
            raise _Unchecked(f"{who} has no output {t.output}")
    ctx = (sid, v, vals, notes, sound, evaluated, overrides or {}, records)
    b = Builder(lr, cache_dir=cache_dir)
    is_contrast = _is_contrast(v)
    all_outputs = sorted({t.output for t in targets})

    def _run_one(label: str, raw_inputs: dict[str, str], raw_sweep: dict[str, str], run_settings: dict, out_prefix: str):
        """Run either the model or pipeline on one condition; returns (out_map, added_list, upstream_refs, fp_info)."""
        resolved_inputs = {
            sym: (_external(ctx, key, input_ports[sym].quantity) if "/" in key and sym in input_ports else key)
            for sym, key in raw_inputs.items()
        }
        resolved_sweep = {
            sym: (_external(ctx, key, input_ports[sym].quantity, as_index=True) if "/" in key and sym in input_ports else key)
            for sym, key in raw_sweep.items()
        }
        out_map = {sym: f"{out_prefix}.{sym}" for sym in all_outputs}
        if pipe is not None:
            p_ins: dict[str, Value] = {}
            for sym, vid in resolved_inputs.items():
                if vid not in vals:
                    raise _Unchecked(f"pipeline input {sym} refers to unknown {vid!r}")
                p_ins[sym] = vals[vid]
            p_sw: dict[str, Value] = {}
            for sym, vid in resolved_sweep.items():
                if vid not in vals:
                    raise _Unchecked(f"pipeline sweep {sym} refers to unknown {vid!r}")
                p_sw[sym] = vals[vid]
            try:
                pres = execute_pipeline(
                    sid, lr, pipe, records, sound, evaluated,
                    pipeline_inputs=p_ins, pipeline_input_refs=raw_inputs,
                    pipeline_sweep=p_sw, settings_override=run_settings,
                    extra_quantities=v.quantities, overrides=overrides,
                    cache_dir=cache_dir,
                )
            except PipelineError as e:
                raise _Unchecked(str(e)) from None
            notes.extend(pres["notes"])
            for sym, oid in out_map.items():
                if sym not in pres["outputs"]:
                    raise _Unchecked(f"pipeline {pipe.id} did not produce output {sym!r}")
                vals[oid] = replace(pres["outputs"][sym], id=oid)
            return out_map, pres["added_inputs"], pres["upstream_refs"], pres["fixed_point"]
        run = Run(id=label, model=v.model, inputs=resolved_inputs, sweep=resolved_sweep,
                  settings=run_settings, outputs=out_map, replicates=v.replicates)
        rr, new = b._do_run(run, vals)
        if not rr.ok:
            raise _Unchecked(rr.error or "the model did not run")
        vals.update(new)
        return out_map, list(rr.added_inputs), [], None

    try:
        if is_contrast:
            if v.perturbed is None and not v.perturbed_settings:
                raise _Unchecked("paired contrast needs `perturbed` or `perturbed_settings`")
            m_in = set(input_ports)
            b_in_raw, b_set_extra = _split_cond_map(v.baseline, m_in, setting_names)
            p_in_raw, p_set_extra = _split_cond_map(v.perturbed, m_in, setting_names)
            base_inputs_raw = {**v.inputs, **b_in_raw}
            pert_inputs_raw = {**base_inputs_raw, **p_in_raw}
            base_settings = {**v.settings, **v.baseline_settings, **b_set_extra}
            pert_settings = {**base_settings, **v.perturbed_settings, **p_set_extra}
            out_map_b, add_b, up_b, fp_b = _run_one(
                f"validation {v.id} (baseline)", base_inputs_raw, v.sweep, base_settings, f"{v.id}.base"
            )
            out_map_p, add_p, up_p, fp_p = _run_one(
                f"validation {v.id} (perturbed)", pert_inputs_raw, v.sweep, pert_settings, f"{v.id}.pert"
            )
            t_results = []
            for t in targets:
                op_enum = t.operator or v.operator
                if op_enum is None:
                    raise _Unchecked(f"contrast target {t.output!r} needs an `operator`")
                op = op_enum.value if hasattr(op_enum, "value") else str(op_enum)
                t_results.append(_eval_contrast_target(ctx, v, op, t, vals[out_map_b[t.output]], vals[out_map_p[t.output]], vals))
            added_all = sorted(set(add_b) | set(add_p))
            up_all = sorted(set(up_b) | set(up_p))
            fp_any = fp_p or fp_b
            if v.targets:
                overall = ("prediction" if v.purpose == ComparisonPurpose.prediction
                           else P.combine([P.Verdict(tr["verdict"]) for tr in t_results]).value)
                out_d: dict[str, Any] = {
                    "status": "checked", "verdict": overall,
                    "operator": v.operator.value if v.operator else None,
                    "target_results": t_results,
                    "computed_value": {tr["output"]: tr["computed_value"] for tr in t_results},
                    "printed_text": {tr["output"]: tr["printed_text"] for tr in t_results},
                    "computed_sign": {tr["output"]: tr["computed_sign"] for tr in t_results},
                    "correspondences": sorted(set(notes)), "added": added_all,
                    "_upstream_refs": up_all,
                }
                if fp_any is not None:
                    out_d["fixed_point"] = fp_any
                return out_d
            tr0 = t_results[0]
            out_d = {
                "status": "checked", "verdict": tr0["verdict"], "operator": tr0["operator"],
                "per_value": tr0.get("per_value"),
                "computed_value": tr0["computed_value"], "computed_se": tr0.get("computed_se"),
                "computed_sign": tr0.get("computed_sign"), "expected_sign": tr0.get("expected_sign"),
                "baseline_value": tr0.get("baseline_value"), "perturbed_value": tr0.get("perturbed_value"),
                "printed_text": tr0.get("printed_text"), "difference": tr0.get("difference"),
                "correspondences": sorted(set(notes)), "added": added_all,
                "_upstream_refs": up_all,
            }
            if fp_any is not None:
                out_d["fixed_point"] = fp_any
            return out_d

        # ---- Single-run validation (single output, multi-output targets, or forward prediction) ----
        out_map, added_all, up_all, fp_info = _run_one(
            f"validation {v.id}", v.inputs, v.sweep, v.settings, v.id
        )

        if v.purpose == ComparisonPurpose.prediction:
            if v.targets:
                t_results = []
                for t in targets:
                    ov = vals[out_map[t.output]]
                    val = ov.values if ov.is_table else ov.value
                    sgn = None if ov.is_table else P.sign_of(ov.value, ov.value or 1.0, ov.se or 0.0)
                    t_results.append({"output": t.output, "verdict": "prediction", "computed_value": val,
                                      "computed_se": ov.ses if ov.is_table else ov.se, "computed_sign": sgn,
                                      "unit": ov.unit})
                out_d = {"status": "checked", "verdict": "prediction", "target_results": t_results,
                         "computed_value": {tr["output"]: tr["computed_value"] for tr in t_results},
                         "correspondences": sorted(set(notes)), "added": sorted(set(added_all)),
                         "_upstream_refs": up_all}
                if fp_info is not None:
                    out_d["fixed_point"] = fp_info
                return out_d
            ov = vals[out_map[targets[0].output]]
            val = ov.values if ov.is_table else ov.value
            sgn = None if ov.is_table else P.sign_of(ov.value, ov.value or 1.0, ov.se or 0.0)
            out_d = {"status": "checked", "verdict": "prediction", "computed_value": val,
                     "computed_se": ov.ses if ov.is_table else ov.se, "computed_sign": sgn,
                     "unit": ov.unit, "printed_text": None, "difference": None,
                     "correspondences": sorted(set(notes)), "added": sorted(set(added_all)),
                     "_upstream_refs": up_all}
            if fp_info is not None:
                out_d["fixed_point"] = fp_info
            return out_d

        if v.targets:
            t_results = []
            for t in targets:
                if not t.against or "/" not in t.against:
                    raise _Unchecked(f"target {t.output!r}: against must name a datum of another record")
                out_qty = vals[out_map[t.output]].quantity
                _external(ctx, t.against, out_qty)
                cr = b._compare(Comparison(id=f"{v.id}.{t.output}", purpose=v.purpose, computed=out_map[t.output],
                                           printed=t.against, conditions_ok=v.conditions_ok,
                                           align_x=t.align_x or v.align_x), vals)
                if not cr.ok:
                    raise _Unchecked(cr.error or "the comparison failed")
                tr = {
                    "output": t.output, "against": t.against, "verdict": cr.verdict, "per_value": cr.per_value,
                    "computed_value": cr.computed_value, "computed_se": cr.computed_se,
                    "printed_text": cr.printed_text, "difference": cr.difference,
                    "conditions_note": cr.conditions_note,
                }
                if cr.alignment is not None:
                    tr["alignment"] = cr.alignment
                if cr.fit is not None:
                    tr["fit"] = cr.fit
                if cr.category is not None:
                    tr["category"] = cr.category
                if cr.spread_per_value is not None:
                    tr["spread_per_value"] = cr.spread_per_value
                t_results.append(tr)
            overall = P.combine([P.Verdict(tr["verdict"]) for tr in t_results]).value
            out_d = {
                "status": "checked", "verdict": overall, "target_results": t_results,
                "computed_value": {tr["output"]: tr["computed_value"] for tr in t_results},
                "printed_text": {tr["output"]: tr["printed_text"] for tr in t_results},
                "correspondences": sorted(set(notes)), "added": sorted(set(added_all)),
                "_upstream_refs": up_all,
            }
            if fp_info is not None:
                out_d["fixed_point"] = fp_info
            return out_d

        # Standard single-output validation (100% backward compatible)
        if not v.against or "/" not in v.against:
            raise _Unchecked("against must name a datum of another record")
        out_qty = vals[out_map[v.output]].quantity
        _external(ctx, v.against, out_qty)
        cr = b._compare(Comparison(id=v.id, purpose=v.purpose, computed=out_map[v.output],
                                   printed=v.against, conditions_ok=v.conditions_ok, align_x=v.align_x), vals)
        if not cr.ok:
            raise _Unchecked(cr.error or "the comparison failed")
        out_d = {
            "prefactor_model": cr.prefactor_model, "implied_prefactor": cr.implied_prefactor,
            "prefactor_note": cr.prefactor_note, "reader_model": cr.reader_model,
            "status": "checked", "verdict": cr.verdict, "per_value": cr.per_value,
            "computed_value": cr.computed_value, "computed_se": cr.computed_se,
            "printed_text": cr.printed_text, "difference": cr.difference,
            "conditions_note": cr.conditions_note, "correspondences": sorted(set(notes)),
            "added": sorted(set(added_all)), "_upstream_refs": up_all,
        }
        if cr.alignment is not None:
            out_d["alignment"] = cr.alignment
        if cr.fit is not None:
            out_d["fit"] = cr.fit
        if cr.category is not None:
            out_d["category"] = cr.category
        if cr.spread_per_value is not None:
            out_d["spread_per_value"] = cr.spread_per_value
        if fp_info is not None:
            out_d["fixed_point"] = fp_info
        return out_d
    except U.UnitError as e:
        raise _Unchecked(str(e)) from None


MAX_JOINT_ENVELOPE = 64


def _validation_input_refs(v, lr: LoadedRecord) -> list[str]:
    """Collect all datum/added/external input references used by a CrossValidation (including pipeline stages)."""
    refs: list[str] = []
    model = model_by_id(lr, v.model) if v.model else None
    pipe = next((p for p in lr.record.pipelines if p.id == v.pipeline), None) if v.pipeline else None
    m_settings = set(model.settings) if model else set()
    m_inputs = set(model.inputs) if model else (set(pipe.inputs) if pipe else set())
    for val in v.inputs.values():
        if isinstance(val, str):
            refs.append(val)
    for mapping in (v.baseline, v.perturbed):
        if not mapping:
            continue
        for k, val in mapping.items():
            if not isinstance(val, str):
                continue
            if model is not None and k in m_settings and k not in m_inputs:
                continue
            refs.append(val)
    if pipe is not None:
        stage_ids = {s.id for s in pipe.stages}
        for st in pipe.stages:
            for ref in st.inputs.values():
                if not isinstance(ref, str) or ref.startswith("$"):
                    continue
                if "." in ref and "/" not in ref and ref.split(".", 1)[0] in stage_ids:
                    continue
                if ref in pipe.inputs and ref not in {d.id for d in lr.record.data} and ref not in {a.id for a in lr.record.added}:
                    continue
                refs.append(ref)
        if pipe.fixed_point:
            for init_ref in pipe.fixed_point.variables.values():
                if isinstance(init_ref, str):
                    refs.append(init_ref)
    return sorted(set(refs))


def _canonical_node(records: dict[str, LoadedRecord], sound: set[str], default_sid: str, ref: str) -> str | None:
    """Resolve a local or cross-record value/run reference (including '<run>.<port>') to its canonical graph node id."""
    if "/" in ref:
        rid, _, lid = ref.partition("/")
    else:
        rid, lid = default_sid, ref
    if rid not in sound or rid not in records:
        return None
    lr_ = records[rid]
    rec_ = lr_.record
    for run in rec_.runs:
        if lid == run.id:
            return g(rid, run.id)
        m = model_by_id(lr_, run.model) if run.model else None
        p = next((x for x in rec_.pipelines if x.id == run.pipeline), None) if run.pipeline else None
        syms = list(m.outputs) if m else (list(p.outputs) if p else list(run.outputs))
        for sym in syms:
            oid = run.outputs.get(sym, f"{run.id}.{sym}")
            if lid == oid or lid == f"{run.id}.{sym}":
                return g(rid, oid)
    if any(d.id == lid for d in rec_.data) or any(a.id == lid for a in rec_.added) or any(c.id == lid for c in rec_.comparisons):
        return g(rid, lid)
    return None


def _trace_provenance_refs(
    sid: str,
    refs: list[str],
    records: dict[str, LoadedRecord],
    sound: set[str],
) -> tuple[set[str], set[str], set[str], dict[str, tuple[str, Any]], set[str]]:
    """Walk input references recursively through local/external runs to leaf data & added nodes.
    Returns (measured_leaves, added_leaves, fitted_leaves, added_with_alts, all_upstream_nodes)."""
    measured: set[str] = set()
    added: set[str] = set()
    fitted: set[str] = set()
    added_alts: dict[str, tuple[str, Any]] = {}
    upstream_nodes: set[str] = set()
    visited: set[tuple[str, str]] = set()

    def walk(rec_id: str, local_ref: str) -> None:
        if "/" in local_ref:
            rid, _, did = local_ref.partition("/")
            walk(rid, did)
            return
        if rec_id not in sound or rec_id not in records:
            return
        key = (rec_id, local_ref)
        if key in visited:
            return
        visited.add(key)
        lr_ = records[rec_id]
        rec_ = lr_.record
        # Check if local_ref is a run output (by output id or '<run>.<port>')
        for run in rec_.runs:
            m = model_by_id(lr_, run.model) if run.model else None
            p = next((x for x in rec_.pipelines if x.id == run.pipeline), None) if run.pipeline else None
            syms = list(m.outputs) if m else (list(p.outputs) if p else list(run.outputs))
            matched_oid = None
            for sym in syms:
                oid = run.outputs.get(sym, f"{run.id}.{sym}")
                if local_ref == oid or local_ref == f"{run.id}.{sym}":
                    matched_oid = oid
                    break
            if matched_oid is not None:
                upstream_nodes.add(g(rec_id, matched_oid))
                upstream_nodes.add(g(rec_id, run.id))
                if m is not None and m.role == ModelRole.fit:
                    fitted.add(g(rec_id, matched_oid))
                    return
                for inp in {**run.inputs, **run.sweep}.values():
                    walk(rec_id, inp)
                if p is not None:
                    stage_ids = {s.id for s in p.stages}
                    for st in p.stages:
                        for ref in st.inputs.values():
                            if not isinstance(ref, str) or ref.startswith("$"):
                                continue
                            if "." in ref and "/" not in ref and ref.split(".", 1)[0] in stage_ids:
                                continue
                            walk(rec_id, ref)
                    if p.fixed_point:
                        for init_ref in p.fixed_point.variables.values():
                            if isinstance(init_ref, str):
                                walk(rec_id, init_ref)
                return
        # Check Added nodes
        a = next((x for x in rec_.added if x.id == local_ref), None)
        if a is not None:
            gid = g(rec_id, a.id)
            upstream_nodes.add(gid)
            added.add(gid)
            if a.alternatives:
                ov_key = a.id if rec_id == sid else gid
                added_alts[ov_key] = (rec_id, a)
            return
        # Check Datum nodes
        d = next((x for x in rec_.data if x.id == local_ref), None)
        if d is not None:
            gid = g(rec_id, d.id)
            upstream_nodes.add(gid)
            if d.origin == Origin.assumed:
                added.add(gid)
            if d.origin == Origin.fitted or d.tuned_to is not None:
                fitted.add(gid)
            elif d.origin in (Origin.measured, Origin.reported):
                measured.add(gid)

    for ref in refs:
        walk(sid, ref)
    return measured, added, fitted, added_alts, upstream_nodes


def _target_series_count(v, evaluated: dict, sound: set[str]) -> int:
    """Count independent constrained outputs/series (1 per scalar or single curve, 2 for mean+spread curve)."""
    total = 0
    for t in _validation_targets(v):
        n = 1
        for ref in (t.against, t.baseline_against):
            if ref and "/" in ref:
                rid, _, did = ref.partition("/")
                if rid in sound:
                    ev = evaluated[rid][0].get(did)
                    if ev is not None and ev.is_table and ev.spread is not None:
                        n = 2
                        break
        total += n
    return max(total, 1)


def _compute_envelope(base_val, alt_vals: list):
    """Compute [min, max] envelope across baseline and alternative computed values."""
    all_v = [base_val, *alt_vals]
    nums = [float(x) for x in all_v if isinstance(x, (int, float)) and not isinstance(x, bool)]
    if isinstance(base_val, (int, float)) and not isinstance(base_val, bool):
        return [min(nums), max(nums)] if nums else None
    if isinstance(base_val, list):
        lists = [x for x in all_v if isinstance(x, list) and len(x) == len(base_val)]
        if not lists:
            return None
        env = []
        for i in range(len(base_val)):
            pts = [float(xs[i]) for xs in lists if isinstance(xs[i], (int, float)) and not isinstance(xs[i], bool)]
            env.append([min(pts), max(pts)] if pts else None)
        return env
    if isinstance(base_val, dict):
        out = {}
        for k in sorted(base_val):
            sub_alts = [x[k] for x in alt_vals if isinstance(x, dict) and k in x]
            sub_env = _compute_envelope(base_val[k], sub_alts)
            if sub_env is not None:
                out[k] = sub_env
        return out or None
    return None


def _alt_override_sets(added_alts: dict[str, tuple[str, Any]], joint: bool) -> tuple[list[dict[str, str]], str | None]:
    """Generate deterministic override dicts for one-at-a-time or joint Cartesian corners."""
    keys = sorted(added_alts)
    if not keys:
        return [], None
    if not joint or len(keys) == 1:
        sets = []
        for k in keys:
            _, a = added_alts[k]
            for alt in sorted(a.alternatives, key=str):
                sets.append({k: alt})
        return sets, None
    # Cartesian corners (excluding all-baseline tuple)
    base_tuple = tuple(added_alts[k][1].printed for k in keys)
    choices = [[added_alts[k][1].printed, *sorted(added_alts[k][1].alternatives, key=str)] for k in keys]
    total = 1
    for c in choices:
        total *= len(c)
    note = None
    if total - 1 > MAX_JOINT_ENVELOPE:
        # Reduce each parameter to [min, max] extreme corners (deterministic) and cap at MAX_JOINT_ENVELOPE
        reduced = []
        for c in choices:
            parsed = []
            for s in c:
                try:
                    parsed.append((P.parse(s).value, s))
                except P.PrintedError:
                    parsed.append((0.0, s))
            parsed.sort(key=lambda t: (t[0], t[1]))
            reduced.append(sorted({parsed[0][1], parsed[-1][1]}))
        choices = reduced
        note = f"joint_envelope capped at {MAX_JOINT_ENVELOPE} extreme corners (full Cartesian grid had {total - 1})"
    combos = [dict(zip(keys, tup)) for tup in product(*choices) if tup != base_tuple]
    if len(combos) > MAX_JOINT_ENVELOPE:
        combos = combos[:MAX_JOINT_ENVELOPE]
        note = f"joint_envelope capped at {MAX_JOINT_ENVELOPE} combinations"
    return combos, note


def _validation_external_records(v, lr: LoadedRecord, target_records: list[str]) -> set[str]:
    """All external record ids required to evaluate a CrossValidation (targets, inputs, contrasts, sweep, pipelines)."""
    ext = set(target_records)
    for ref in _validation_input_refs(v, lr):
        if "/" in ref:
            ext.add(ref.split("/", 1)[0])
    for ref in (v.sweep or {}).values():
        if isinstance(ref, str) and "/" in ref:
            ext.add(ref.split("/", 1)[0])
    if v.pipeline:
        pipe = next((p for p in lr.record.pipelines if p.id == v.pipeline), None)
        if pipe is not None:
            for st in pipe.stages:
                if "/" in st.model:
                    ext.add(st.model.split("/", 1)[0])
    return ext


def _validations(records, sound, evaluated, cache_dir=None, only: set[str] | None = None) -> list[dict]:
    """Each record's models judged against measurements or paired contrasts in other records (validations.yaml)."""
    out = []
    for sid in sorted(records):
        if sid not in sound or (only is not None and sid not in only):
            continue
        lr = records[sid]
        for v in sorted(lr.record.validations, key=lambda x: x.id):
            primary_against, other, all_others = _validation_refs(v)
            if only is not None:
                req_ext = _validation_external_records(v, lr, all_others)
                if any(r not in only for r in req_ext):
                    continue
            model_ref = g(sid, v.model) if v.model else g(sid, v.pipeline or "")
            entry = {
                "id": g(sid, v.id), "record": sid, "model": model_ref,
                "against": primary_against, "purpose": v.purpose.value,
                "against_record": other, "against_records": all_others,
                "basis": v.basis, "correspondences": [], "added": [],
            }
            if v.pipeline:
                entry["pipeline"] = g(sid, v.pipeline)
            if v.baseline_against and v.perturbed_against:
                entry["baseline_against"] = v.baseline_against
                entry["perturbed_against"] = v.perturbed_against
            out.append(entry)
            try:
                res = _eval_validation_once(sid, lr, v, records, sound, evaluated, cache_dir)
            except _Unchecked as e:
                entry["status"] = f"cannot be checked: {e}"
                continue
            entry.update(res)

            # ---- Origin & DOF accounting + cross-record parameter envelopes ----
            refs = _validation_input_refs(v, lr)
            extra_refs = res.pop("_upstream_refs", [])
            measured, added_g, fitted_g, added_alts, upstream_nodes = _trace_provenance_refs(
                sid, sorted(set(refs) | set(extra_refs)), records, sound
            )
            dof = {
                "n_measured_inputs": len(measured),
                "n_added_inputs": len(added_g),
                "n_fitted_or_tuned_inputs": len(fitted_g),
                "n_independent_targets": _target_series_count(v, evaluated, sound),
            }
            added_display = sorted({(x.split("/", 1)[1] if x.startswith(f"{sid}/") else x) for x in added_g} | set(entry.get("added", [])))
            entry["added"] = added_display
            entry["from_added"] = sorted(added_g)
            entry["from_tuned"] = sorted(fitted_g)
            entry["dof"] = dof
            entry["_upstream_nodes"] = sorted(upstream_nodes)

            # Propagate Added.alternatives (one-at-a-time by default, or Cartesian corners if joint_envelope)
            ov_sets, env_note = _alt_override_sets(added_alts, v.joint_envelope)
            alt_results = []
            alt_vals = []
            base_verdict = entry.get("verdict")
            base_sign = entry.get("computed_sign")
            for ov in ov_sets:
                try:
                    ares = _eval_validation_once(sid, lr, v, records, sound, evaluated, cache_dir, overrides=ov)
                    ares.pop("_upstream_refs", None)
                    changed = (
                        ares.get("computed_sign") != base_sign
                        if v.purpose == ComparisonPurpose.prediction
                        else ares.get("verdict") != base_verdict
                    )
                    alt_results.append({
                        "overrides": ov, "status": "checked",
                        "verdict": ares.get("verdict"), "computed_value": ares.get("computed_value"),
                        "computed_sign": ares.get("computed_sign"), "verdict_changed": bool(changed),
                    })
                    alt_vals.append(ares.get("computed_value"))
                except _Unchecked as e:
                    alt_results.append({
                        "overrides": ov, "status": f"cannot be checked: {e}",
                        "verdict": None, "computed_value": None, "verdict_changed": True,
                    })
            entry["alternatives"] = alt_results
            entry["envelope"] = _compute_envelope(entry.get("computed_value"), alt_vals) if alt_results else None
            entry["depends_on_added"] = any(a["verdict_changed"] for a in alt_results)
            if env_note:
                entry["envelope_note"] = env_note
    return out


def _degeneracies(records: dict[str, LoadedRecord], sound: set[str], validations: list[dict]) -> list[dict]:
    """Flag when two or more validations in a record test different single-input perturbations
    of the same model against the same target(s) and both reproduce."""
    by_id = {x["id"]: x for x in validations}
    groups: dict[tuple, list[dict]] = {}
    for sid in sorted(sound):
        lr = records[sid]
        for v in sorted(lr.record.validations, key=lambda x: x.id):
            vid = g(sid, v.id)
            entry = by_id.get(vid)
            if not entry or entry.get("status") != "checked" or entry.get("verdict") != "reproduced":
                continue
            if not _is_contrast(v):
                continue
            base_eff = {**v.inputs, **(v.baseline or {}), **v.baseline_settings}
            pert_eff = {**(v.perturbed or {}), **v.perturbed_settings}
            changed = sorted(k for k, val in pert_eff.items() if base_eff.get(k) != val)
            if len(changed) != 1:
                continue
            target_sig = tuple(
                (t.output or "", (t.operator or v.operator).value if (t.operator or v.operator) else "",
                 t.against or "", t.baseline_against or "", t.perturbed_against or "", t.expected_sign or "")
                for t in _validation_targets(v)
            )
            groups.setdefault((sid, entry["model"], target_sig), []).append({
                "id": vid, "input": changed[0], "target": entry.get("against") or str(target_sig),
            })
    out = []
    for (sid, model_ref, _sig), items in sorted(groups.items()):
        inputs = sorted({x["input"] for x in items})
        if len(inputs) < 2:
            continue
        vids = sorted(x["id"] for x in items)
        tgt = items[0]["target"]
        out.append({
            "record": sid,
            "model": model_ref,
            "target": tgt,
            "perturbed_inputs": inputs,
            "validations": vids,
            "detail": (
                f"{model_ref} reproduces {tgt} under distinct single-input perturbations of "
                f"{', '.join(inputs)} ({', '.join(vids)}): non-identifiable at this observable set"
            ),
        })
    return out


class _Unchecked(Exception):
    pass


def _external(ctx, key: str, want_quantity: str, as_index: bool = False) -> str:
    """Another record's value (datum, added, or '<run>.<port>'), put into `vals` under the quantity this record names it as."""
    sid, v, vals, notes, sound, evaluated, overrides, records = ctx
    rid = key.split("/", 1)[0]
    try:
        ext, _canon = resolve_external_value(records, sound, evaluated, key, overrides)
    except PipelineError as e:
        raise _Unchecked(str(e)) from None
    there = ext.index_quantity if as_index else ext.quantity
    if there != want_quantity or rid != sid:
        if v.quantities.get(f"{rid}/{there}") != want_quantity:
            raise _Unchecked(f"say which quantity of {sid} {rid}/{there} is (quantities): "
                             f"the model expects {want_quantity!r}")
        notes.append(f"{rid}/{there} = {sid}/{want_quantity}")
    here = f"{key}#index" if as_index else key
    upd = {"index_quantity": want_quantity} if as_index else {"quantity": want_quantity}
    if not as_index and ext.index_quantity:  # a curve: its index is named here too, where it is said
        idx_here = v.quantities.get(f"{rid}/{ext.index_quantity}")
        if idx_here:
            upd["index_quantity"] = idx_here
            notes.append(f"{rid}/{ext.index_quantity} = {sid}/{idx_here}")
    vals[here] = replace(ext, id=here, **upd)
    return here


def check_validations(root: str | Path, only: list[str], cache_dir: Path | None = None) -> list[dict]:
    """The validations between the named records, each record built on its own (for a job's gate)."""
    records, _ = _load(Path(root))
    sound, evaluated = set(), {}
    for sid in sorted(set(only)):
        if sid not in records or not validate(records[sid], run=False).sound:
            continue
        b = Builder(records[sid], cache_dir=cache_dir).build()
        if not b.problems:
            sound.add(sid)
            evaluated[sid] = (b.values, b.runs, b.comparisons)
    return _validations(records, sound, evaluated, cache_dir, only=set(only))


def cross_id(x: dict) -> str:
    """The global id of one cross-paper check."""
    return f"cross:{x['relation']}:{x['run']}:{x.get('printed', '-')}:{x['model']}"


def _graph(records, sound, cross, validations: list[dict] | None = None) -> nx.DiGraph:
    G = nx.DiGraph()
    for sid in sorted(sound):
        rec = records[sid].record
        for d in rec.data:
            G.add_node(g(sid, d.id))
            if _from_source(records[sid], d) and _cited_from(records[sid], d):
                G.add_edge(g(_cited_record(records[sid], d), _cited_from(records[sid], d)), g(sid, d.id))
        for a in rec.added:
            G.add_node(g(sid, a.id))
        for r in rec.runs:
            for vid in {**r.inputs, **r.sweep}.values():
                src = _canonical_node(records, sound, sid, vid)
                if src is not None:
                    G.add_edge(src, g(sid, r.id))
            m = model_by_id(records[sid], r.model) if r.model else None
            p = next((x for x in rec.pipelines if x.id == r.pipeline), None) if r.pipeline else None
            if p is not None:
                stage_ids = {s.id for s in p.stages}
                for st in p.stages:
                    for ref in st.inputs.values():
                        if not isinstance(ref, str) or ref.startswith("$"):
                            continue
                        if "." in ref and "/" not in ref and ref.split(".", 1)[0] in stage_ids:
                            continue
                        src = _canonical_node(records, sound, sid, ref)
                        if src is not None:
                            G.add_edge(src, g(sid, r.id))
                if p.fixed_point:
                    for init_ref in p.fixed_point.variables.values():
                        if isinstance(init_ref, str):
                            src = _canonical_node(records, sound, sid, init_ref)
                            if src is not None:
                                G.add_edge(src, g(sid, r.id))
            for sym in (m.outputs if m else (p.outputs if p else r.outputs)):
                oid = r.outputs.get(sym, f"{r.id}.{sym}")
                G.add_edge(g(sid, r.id), g(sid, oid))
        for c in rec.comparisons:
            G.add_edge(g(sid, c.computed), g(sid, c.id))
            G.add_edge(g(sid, c.printed), g(sid, c.id))
    for x in cross:
        if x.get("status") == "checked":
            cid = cross_id(x)
            G.add_edge(x["run"], cid)
            G.add_edge(x["printed"], cid)
    for v in (validations or []):
        if v.get("status") != "checked":
            continue
        vid = v["id"]
        G.add_node(vid)
        for up in v.get("_upstream_nodes") or []:
            G.add_edge(up, vid)
        for ref in (v.get("against"), v.get("baseline_against"), v.get("perturbed_against")):
            if ref and "/" in ref and " -> " not in ref:
                src = _canonical_node(records, sound, v["record"], ref)
                if src is not None:
                    G.add_edge(src, vid)
        for tr in v.get("target_results") or []:
            for ref in (tr.get("against"), tr.get("baseline_against"), tr.get("perturbed_against")):
                if ref and "/" in ref:
                    src = _canonical_node(records, sound, v["record"], ref)
                    if src is not None:
                        G.add_edge(src, vid)
    return G


# --------------------------------------------------------------------------


def build_synthesis(root: str | Path, cache_dir: Path | None = None, save_readings: bool = False) -> dict:
    """Build every record under `root` and the Synthesis. With save_readings, the numbers read from
    each record's figures are saved beside it (DECISIONS, Saved figure readings)."""
    root = Path(root)
    records, papers = _load(root)
    builds: dict[str, RecordBuild] = {}
    sound: set[str] = set()
    for sid in sorted(records):
        lr = records[sid]
        rep = validate(lr, run=False)
        b = Builder(lr, cache_dir=cache_dir).build() if rep.sound else None
        if b is not None and save_readings:
            _save_readings(lr, b.figures)
        builds[sid] = b
        papers[sid] = _paper_summary(lr, b, rep)
        if papers[sid]["sound"]:
            sound.add(sid)

    # relations: tested the same way, wherever they were entered
    rels, results = {}, {}
    for sid in sorted(sound):
        for rel in records[sid].record.relations:
            key = g(sid, rel.id)
            rels[key] = (rel, sid)
            results[key] = test_relation(rel, {k: records[k] for k in sound}, source=sid, cache_dir=cache_dir)
    # relation ids are local to a record; key them globally so two records never collide
    fams = compute_families([r.model_copy(update={"id": k}) for k, (r, _) in rels.items()], results)

    cited = _cited_values(records, sound, builds)
    evaluated = {sid: (builds[sid].values, builds[sid].runs, builds[sid].comparisons) for sid in sound}
    cross = _cross_checks(records, sound, results, rels, evaluated, cache_dir)
    validations = _validations(records, sound, evaluated, cache_dir)
    degeneracies = _degeneracies(records, sound, validations)
    G = _graph(records, sound, cross, validations)
    for v in validations:
        v.pop("_upstream_nodes", None)

    def implications_of(node: str) -> list[str]:
        return sorted(nx.descendants(G, node)) if node in G else []

    # ---- findings -----------------------------------------------------------
    findings = []
    for sid in sorted(sound):
        lr, b = records[sid], builds[sid]
        # comparisons computed by a corrected variant say what a correction explains; they make no finding of their own
        mods = {m.id: m for m in lr.record.models}
        run_model = {r.id: r.model for r in lr.record.runs}

        def variant_of(c, _b=b, _mods=mods, _rm=run_model):
            v = _b.values.get(c.computed)
            m = _mods.get(_rm.get(v.run)) if v is not None and v.run else None
            return m if m is not None and m.variant_of else None

        rescued: dict[str, list[str]] = {}
        for c in lr.record.comparisons:
            cr, vm = b.comparisons.get(c.id), variant_of(c)
            if vm is not None and cr and cr.ok and cr.verdict in ("reproduced", "close"):
                eqs = ", ".join(x.equation for x in vm.corrections)
                rescued.setdefault(c.printed, []).append(f"{cr.verdict} by {vm.id}, which corrects {eqs}")
        for c in lr.record.comparisons:
            cr = b.comparisons.get(c.id)
            if variant_of(c) is not None:
                continue
            if c.purpose == ComparisonPurpose.reproduction and cr and cr.ok and cr.verdict == "not reproduced":
                pd = _datum(lr, c.printed)
                detail = _not_reproduced_detail(cr, pd, b.values.get(c.printed))
                if c.printed in rescued:
                    detail += "; " + "; ".join(sorted(rescued[c.printed]))
                if cr.prefactor_note:
                    detail += f"; {cr.prefactor_note}"
                kind = "not_reproduced"
                if cr.reader_model:  # the reader's stand-in missed, not (necessarily) the paper
                    kind = "reader_model_differs"
                    detail = (f"the reader's model {cr.reader_model}, not the paper's own analysis, misses the printed "
                              f"result: {detail}")
                findings.append({
                    "kind": kind, "subject": g(sid, c.printed), "source": sid,
                    "detail": detail,
                    "page": pd.citation.page if pd else None, "quote": pd.citation.quote if pd else None,
                    "trace": sorted({g(sid, c.id), g(sid, c.computed), g(sid, c.printed)}),
                })
        for ref in b.refinements.values():
            if ref.get("belongs_to") == "numerics":
                at_one = next(x for x in ref["series"] if x["factor"] == 1)  # the paper's own setting
                findings.append({
                    "kind": "belongs_to_numerics", "subject": g(sid, ref["id"]), "source": sid,
                    "detail": (f"output {ref['output']} of {ref['run']} keeps changing as {ref['setting']} is refined "
                               f"(last change {_fmt(ref['changes'][-1])} > tolerance {ref['tolerance']})")
                    if not ref["settles"] else
                              (f"output {ref['output']} of {ref['run']} settles as {ref['setting']} is refined, but at "
                               f"{_fmt(ref['series'][-1]['value'])}, a change of {_shift(ref)} from "
                               f"{_fmt(at_one['value'])} at the paper's setting (tolerance {ref['tolerance']})"),
                    "trace": [g(sid, ref["run"])],
                })
        for alt in b.alternatives:
            if alt["verdict_changes"]:
                findings.append({
                    "kind": "depends_on_added_input", "subject": g(sid, alt["added"]), "source": sid,
                    "detail": f"with {alt['added']} = {alt['alternative']} instead of {alt['baseline']}: " + "; ".join(
                        f"{c['comparison']} {c['baseline']} → {c['alternative']}" for c in alt["verdict_changes"]),
                    "trace": sorted(g(sid, c["comparison"]) for c in alt["verdict_changes"]),
                })
    for key in sorted(results):
        res = results[key]
        rel, sid = rels[key]
        if res.status == "refuted" and rel.provenance == Provenance.stated:
            findings.append({
                "kind": "refuted_relation", "subject": key, "source": sid,
                "detail": f"{sid} states {rel.a} {res.kind.replace('_', ' ')} {rel.b}; the test refutes it: {res.detail}",
                "page": rel.citation.page if rel.citation else None, "quote": rel.citation.quote if rel.citation else None,
                "trace": [rel.a, rel.b],
            })
    for x in cross:
        if x.get("status") == "checked" and x["verdict"] == "not reproduced" and x.get("own_verdict") in ("reproduced", "close"):
            findings.append({
                "kind": "family_conflict", "subject": x["printed"], "source": x["on_inputs_of"],
                "detail": f"{x['model']} on the inputs of {x['run']} gives {_fmt(x['computed_value'])}, printed {x['printed_text']}, "
                          f"though the paper's own model reproduces it",
                "trace": sorted([x["relation"], x["run"], x["printed"]]),
            })
    for c in cited:
        if c.get("verdict") == "not reproduced":
            findings.append({
                "kind": "cited_value", "subject": c["datum"], "source": c["datum"].split("/")[0],
                "detail": f"printed {c['printed']}, said to come from {c.get('cited_record', c['from_source'])}, "
                          f"which prints {c['cited_printed']}" + (f" ({c['convention']})" if c.get("convention") else ""),
                "page": c["page"], "trace": [c["datum"], g(c.get("cited_record", c["from_source"]), c["from_datum"])],
            })
    for deg in degeneracies:
        findings.append({
            "kind": "non_identifiable",
            "signal_kind": "choice",
            "informational": True,
            "subject": deg["model"],
            "source": deg["record"],
            "detail": deg["detail"],
            "trace": deg["validations"],
        })
    findings = _group(findings)
    for f in findings:
        f["implicates"] = [n for n in implications_of(f["subject"]) if n not in f.get("trace", [])]
    findings.sort(key=lambda f: (f["kind"], f["subject"]))

    # Attach inherited upstream findings onto each checked validation
    for v in validations:
        if v.get("status") != "checked":
            continue
        vid = v["id"]
        anc = nx.ancestors(G, vid) if vid in G else set()
        up_f = sorted({f"{f['kind']}:{f['subject']}" for f in findings
                       if not f.get("informational") and (f["subject"] in anc or any(t in anc for t in f.get("trace", [])))})
        v["upstream_findings"] = up_f

    # ---- references ---------------------------------------------------------
    refs = []
    for sid in sorted(sound):
        rec = records[sid].record
        for r in rec.references:
            settle = sorted(g(sid, q.id) for q in rec.questions if r.id in q.about or (r.source and r.source in q.about))
            refs.append({"source": sid, "id": r.id, "label": r.label, "text": r.text, "cites": r.source,
                         "in_record": bool(r.source and r.source in sound), "would_settle": settle})
    refs.sort(key=lambda r: (-len(r["would_settle"]), r["in_record"], r["source"], r["label"]))

    return {
        "papers": dict(sorted(papers.items())),
        "relations": [results[k].to_json() | {"key": k} for k in sorted(results)],
        "families": fams,
        "cross_checks": cross,
        "validations": validations,
        "degeneracies": degeneracies,
        "cited_values": cited,
        "findings": findings,
        "references": refs,
        "implications_of": implications_of,
        "builds": {sid: b.to_json() for sid, b in sorted(builds.items()) if b is not None},
    }


def _shift(ref: dict) -> str:
    """The change from the paper's setting, as a percentage when the tolerance is relative."""
    if str(ref["tolerance"]).strip().endswith("%"):
        return f"{ref['shift'] * 100:.0f}%"
    return _fmt(ref["shift"])


def _not_reproduced_detail(cr, pd, value=None) -> str:
    """What does not follow: for a table or a figure curve, the failing points by their index."""
    if not cr.per_value or pd is None or (pd.table is None and value is None):
        return f"printed {cr.printed_text}; the paper's own model and inputs give {_fmt(cr.computed_value)}"
    if pd.table is not None:
        iq, iu, idx = pd.table.index_quantity, pd.table.index_unit, list(pd.table.index)
    else:
        iq, iu, idx = value.index_quantity, value.index_unit, [f"{x:g}" for x in value.index]
    bad = [i for i, v in enumerate(cr.per_value) if v == "not reproduced"]
    rest = [v for i, v in enumerate(cr.per_value) if i not in bad and v != "no verdict"]
    unit = "" if iu in ("", "1", "dimensionless") else f" {iu}"
    rows = "; ".join(f"at {iq} = {idx[i]}{unit}, printed "
                     f"{cr.printed_text[i]}, computed {_fmt(cr.computed_value[i])}" for i in bad)
    tail = ""
    if rest:
        tail = (f"; the {len(rest)} other values reproduce" if all(v == "reproduced" for v in rest)
                else f"; of the {len(rest)} other values, " + ", ".join(
                    f"{rest.count(k)} {k}" for k in ("reproduced", "close") if rest.count(k)))
    return f"{rows}{tail}"


def _group(findings: list[dict]) -> list[dict]:
    """One finding per (kind, subject). The details of every comparison or
    alternative behind it become its evidence; traces are merged."""
    groups: dict[tuple, dict] = {}
    for f in sorted(findings, key=lambda f: (f["kind"], f["subject"], f["detail"])):
        key = (f["kind"], f["subject"])
        if key not in groups:
            groups[key] = {**f, "evidence": [f["detail"]], "trace": list(f.get("trace", []))}
        else:
            g = groups[key]
            g["evidence"].append(f["detail"])
            g["trace"] = sorted(set(g["trace"]) | set(f.get("trace", [])))
            g["page"] = g.get("page") or f.get("page")
    for g in groups.values():
        if len(g["evidence"]) > 1:
            g["detail"] = f"{g['evidence'][0]} (and {len(g['evidence']) - 1} more lines of evidence)"
    return list(groups.values())


def _fmt(x) -> str:
    if isinstance(x, list):
        return "[" + ", ".join(_fmt(v) for v in x) + "]"
    if isinstance(x, float):
        return f"{x:.4g}"
    return str(x)


def to_json(syn: dict) -> dict:
    """The synthesis as plain data, without per-record builds and helpers."""
    return {k: v for k, v in syn.items() if not callable(v) and k != "builds"}
