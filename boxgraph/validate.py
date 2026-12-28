"""Soundness of a record (02-boxgraph.md).

A record is sound when every value traces to the paper or is labelled as
added, every model that can be made to run does run, and units and
quantities agree. Soundness is about the record; whether the paper
reproduces is what the record reports, so a not-reproduced verdict is never
an error here.

Errors make a record unsound. Warnings are things a careful reader should
look at but that the design does not forbid.
"""

from __future__ import annotations

import ast
import math
import re
import unicodedata
from dataclasses import dataclass, field
from difflib import SequenceMatcher
from pathlib import Path

import networkx as nx

from . import precision as P
from . import specimens as SP
from . import units as U
from .engine import Builder, parse_tolerance
from .registry import check_record
from .schema import AUTHORED_ORIGINS, ComparisonPurpose, Origin
from .schemes import problems as scheme_problems
from .sources import code_lines, read_cells, tree_digest
from .store import LoadedRecord, RecordLoadError, load_record, load_registry, load_specimens


@dataclass
class Report:
    source: str
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def sound(self) -> bool:
        return not self.errors

    def text(self) -> str:
        lines = [f"{self.source}: {'SOUND' if self.sound else 'NOT SOUND'} ({len(self.errors)} errors, {len(self.warnings)} warnings)"]
        lines += [f"  ERROR   {e}" for e in self.errors]
        lines += [f"  warning {w}" for w in self.warnings]
        return "\n".join(lines)


# --------------------------------------------------------------------------
# Quotes: is the cited text on the cited page? Tolerant of OCR noise.
# --------------------------------------------------------------------------

_OCR_MAP = str.maketrans({
    "γ": "y", "ν": "v", "µ": "u", "μ": "u", "τ": "t", "κ": "k", "α": "a", "β": "b", "ε": "e",
    "ρ": "p", "ω": "w", "ι": "i", "ο": "o", "π": "n", "η": "n", "χ": "x", "δ": "d", "λ": "l",
    "0": "o", "1": "l", "|": "l", "!": "l", "5": "s",
})



CATEGORY = "category"  # the unit and dimension of a label (DECISIONS, Categorical results)

def _value_or_none(text: str | None) -> float | None:
    try:
        return P.parse(text).value if text is not None else None
    except P.PrintedError:
        return None


def bound_value(ref, end: str, unit: str) -> float:
    """The value a datum gives as one end of a range, in a unit: its own value, or the matching end if it is printed as a range."""
    p = P.parse(ref.printed)
    x = (p.lo if end == "lower" else p.hi) if p.how == "range" else p.value
    return U.convert(x, ref.unit, unit, getattr(ref, "scale", "linear"), "linear")


def _trivial(x: float) -> bool:
    """A number code holds for its own sake: a small whole number, a half, or a power of ten."""
    if (x == int(x) and abs(x) <= 12) or abs(x) == 0.5:
        return True
    lg = math.log10(abs(x))
    return abs(lg - round(lg)) < 1e-12


def code_constants(path: Path) -> list[float]:
    """The numbers written in a model's code, a leading minus included, without those any code holds."""
    try:
        tree = ast.parse(path.read_text())
    except (OSError, SyntaxError, ValueError):
        return []
    neg = {id(n.operand) for n in ast.walk(tree) if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub)}
    out = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and not isinstance(n.value, bool):
            x = -float(n.value) if id(n) in neg else float(n.value)
            if math.isfinite(x) and not _trivial(x):
                out.add(x)
    return sorted(out)


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s).lower().translate(_OCR_MAP)
    return re.sub(r"[^a-z0-9]", "", s)


def quote_on_page(quote: str, page: str, threshold: float = 0.8) -> bool:
    q, t = _norm(quote), _norm(page)
    if not q:
        return False
    if q in t:
        return True
    if len(q) < 6:
        return False
    n = len(q)
    step = max(1, n // 6)
    best = 0.0
    for i in range(0, max(1, len(t) - n + 1), step):
        window = t[i:i + int(n * 1.25)]
        r = SequenceMatcher(None, q, window, autojunk=False).ratio()
        if r > best:
            best = r
            if best >= threshold:
                return True
    return False


# --------------------------------------------------------------------------


def validate(lr: LoadedRecord, run: bool = True, cache_dir: Path | None = None) -> Report:
    rec = lr.record
    rep = Report(source=rec.source.id)
    E, W = rep.errors.append, rep.warnings.append

    # ---- something was read --------------------------------------------------
    if lr.path.name != rec.source.id:
        E(f"source id {rec.source.id!r} does not match the record's folder {lr.path.name!r}")
    if not rec.data and not rec.models:
        E("the record holds no data and no models: nothing has been read into it yet")

    # ---- ids --------------------------------------------------------------
    ids: dict[str, str] = {}
    groups = [("quantity", rec.quantities), ("datum", rec.data), ("added", rec.added), ("model", rec.models),
              ("pipeline", rec.pipelines), ("run", rec.runs), ("comparison", rec.comparisons),
              ("refinement", rec.refinements), ("question", rec.questions), ("reference", rec.references),
              ("relation", rec.relations), ("figure", rec.figures)]
    for kind, items in groups:
        for it in items:
            key = it.id if kind != "quantity" else "quantity:" + it.id
            if key in ids:
                E(f"duplicate id {it.id!r} ({ids[key]} and {kind})")
            ids[key] = kind
    for r in rec.runs:
        for oid in r.outputs.values():
            if oid in ids:
                E(f"run {r.id}: output id {oid!r} collides with an existing {ids[oid]}")
            ids[oid] = "output"
    quantities = {q.id: q for q in rec.quantities}
    printed_numbers: dict[float, str] = {}  # number -> the values of the record printed as it
    for x in sorted([*rec.data, *rec.added], key=lambda x: x.id):
        num = _value_or_none(getattr(x, "printed", None))
        if num is not None and not _trivial(num):
            printed_numbers[num] = ", ".join(filter(None, [printed_numbers.get(num), f"{x.id} ({x.printed} {x.unit})"]))

    # ---- quantities ---------------------------------------------------------
    for q in rec.quantities:
        if q.dimension == CATEGORY:  # a quantity whose values are labels (DECISIONS, Categorical results)
            continue
        try:
            U.parse_dimension(q.dimension)
        except U.UnitError as e:
            E(f"quantity {q.id}: {e}")

    # sign and reference conventions (DECISIONS, Sign and reference conventions)
    refs_here = {x.id: x for x in [*rec.data, *rec.added]}
    for q in rec.quantities:
        cv = q.convention
        if cv is None or cv.reference != "relative":
            continue
        if cv.relative_to is None:
            W(f"quantity {q.id}: its values are relative to a reference the record does not give (convention.relative_to): "
              f"they cannot be compared with another record's until it is given or added")
            continue
        ref = refs_here.get(cv.relative_to)
        if ref is None:
            E(f"quantity {q.id}: convention is relative to {cv.relative_to!r}, which is not a datum or added input of this record")
        elif getattr(ref, "printed", None) is None:
            E(f"quantity {q.id}: convention is relative to {cv.relative_to!r}, which is not a single printed value")
        elif ref.quantity in quantities:
            try:
                same = U.parse_dimension(quantities[ref.quantity].dimension) == U.parse_dimension(q.dimension)
            except U.UnitError:
                same = True
            if not same:
                E(f"quantity {q.id}: convention is relative to {cv.relative_to!r}, of another dimension")

    # links a job looked for and did not enter (DECISIONS, Sources with no tested link)
    for dc in rec.declined:
        if dc.with_ == rec.source.id:
            E(f"declined {dc.id}: names this record ({rec.source.id}) as the other side")
        if not dc.reason.strip():
            E(f"declined {dc.id}: needs its reason")

    # the specimens the corpus names for this record (DECISIONS, Specimen identity)
    try:
        for spid, label in SP.unused_labels(lr, load_specimens(lr.path)):
            W(f"specimens.yaml gives this record the label {label!r} for {spid}, which none of its data or runs carries")
    except RecordLoadError as e:
        W(f"the corpus's specimens cannot be read: {e}")

    # the corpus's quantity registry, if it has one (DECISIONS, Quantity registry)
    try:
        reg_errors, reg_warnings = check_record(lr, load_registry(lr.path))
    except RecordLoadError as e:
        reg_errors, reg_warnings = [], [f"the corpus registry cannot be read: {e}"]
    for e in reg_errors:
        E(e)
    for w in reg_warnings:
        W(w)

    def check_unit(where: str, unit: str, qid: str):
        if qid not in quantities:
            E(f"{where}: unknown quantity {qid!r}")
            return
        if (quantities[qid].dimension == CATEGORY) != (unit == CATEGORY):
            E(f"{where}: a label is written with unit {CATEGORY!r} and a quantity of dimension {CATEGORY!r}, "
              f"but unit {unit!r} and quantity {qid!r} ({quantities[qid].dimension}) do not match")
            return
        if unit == CATEGORY:
            return
        try:
            if not U.unit_matches_dimension(unit, quantities[qid].dimension):
                E(f"{where}: unit {unit!r} has dimension {U.dimension_of(unit)}, but quantity {qid!r} is {quantities[qid].dimension}")
        except U.UnitError as e:
            E(f"{where}: {e}")

    # ---- code and data sources --------------------------------------------
    kind = rec.source.kind.value
    unpaged = kind in ("software", "dataset")
    what = "code" if kind == "software" else "data"
    src_path = lr.source_file() if unpaged else None
    if unpaged:
        if not rec.source.version:
            E(f"a {kind} source needs `version`: the digest of the {what} read (sha256:...) or a commit")
        if not rec.source.licence:
            E(f"a {kind} source needs `licence`: its SPDX id, or 'none stated'")
        if src_path is None:
            msg = f"the {what} ({rec.source.file!r}) was not found"
            (E if run else W)(msg if run else msg + "; its citations were checked for structure only")
        elif (rec.source.version or "").startswith("sha256:") and tree_digest(src_path) != rec.source.version:
            E(f"the {what} at {rec.source.file!r} changed since it was read (its digest is {tree_digest(src_path)}); "
              "read it again")

    # ---- citations --------------------------------------------------------
    page_lo, page_hi = (rec.source.page_range or [None, None])

    def check_citation(where: str, c):
        if c is None or c.none is not None:
            return
        if c.file is not None or c.sheet is not None:
            if c.file is not None and kind != "software":
                E(f"{where}: cites a file and lines, but this source is not code")
            if c.sheet is not None and kind != "dataset":
                E(f"{where}: cites a sheet and cells, but this source is not a dataset")
            if c.file is not None and src_path is not None:
                text = code_lines(src_path, c.file, c.lines)
                if text is None:
                    E(f"{where}: line(s) {c.lines} of {c.file} do not exist in the code")
                elif c.quote and not quote_on_page(c.quote, text):
                    E(f"{where}: quote not found on line(s) {c.lines} of {c.file}: {c.quote!r}")
            return
        if c.page is None:
            return
        if page_lo is not None and not (page_lo <= c.page <= page_hi):
            E(f"{where}: page {c.page} is outside this source's pages {page_lo}-{page_hi}")
        if not c.quote:
            W(f"{where}: citation has no quote, so it cannot be checked")
            return
        if not lr.has_text():
            return
        text = lr.page_text(c.page)
        if text is None:
            E(f"{where}: no text for page {c.page}")
        elif not quote_on_page(c.quote, text):
            E(f"{where}: quote not found on page {c.page}: {c.quote!r}")

    if not lr.has_text() and not unpaged:
        W("no extracted page text (text/); quotes were not checked")

    def check_cells(where: str, d):
        """A value cited from a spreadsheet must be what its cells hold, at the printed precision."""
        c = d.citation
        if c is None or c.sheet is None or src_path is None or not src_path.is_file():
            return
        try:
            cells = read_cells(src_path, c.sheet, c.cells)
        except (KeyError, ValueError, OSError) as e:
            E(f"{where}: cells {c.sheet}!{c.cells} cannot be read: {e}")
            return
        printed = [d.printed] if d.printed is not None else list(d.table.values) if d.table is not None else []
        if len(cells) != len(printed):
            E(f"{where}: cites {len(cells)} cell(s) in {c.sheet}!{c.cells} for {len(printed)} value(s)")
            return
        for text, cell in zip(printed, cells):
            if not isinstance(cell, (int, float)):
                E(f"{where}: cell in {c.sheet}!{c.cells} holds {cell!r}, not a number")
                continue
            try:
                ok = P.verdict(float(cell), P.parse(text)) == P.Verdict.reproduced
            except P.PrintedError:
                continue
            if not ok:
                E(f"{where}: printed {text!r}, but its cell in {c.sheet}!{c.cells} holds {cell}")

    datum_ids = {d.id for d in rec.data}

    def fitted_to(where: str, names: list[str], own: str | None = None) -> None:
        """The data a value or a model is fitted to are data of this record, or '<record>/<datum>' of another
        (which only a build of both can check)."""
        for name in names:
            if name == own:
                E(f"{where}: fitted_to names the value itself")
            elif "/" not in name and name not in datum_ids:
                E(f"{where}: fitted_to refers to unknown datum {name!r}")

    # ---- data ---------------------------------------------------------------
    for d in rec.data:
        where = f"datum {d.id}"
        check_unit(where, d.unit, d.quantity)
        if d.category is not None and d.category not in d.categories:
            E(f"{where}: label {d.category!r} is not one of its categories {d.categories}")
        if (d.category is not None) != (d.unit == CATEGORY):
            E(f"{where}: a label (`category`) and the unit {CATEGORY!r} go together")
        check_citation(where, d.citation)
        check_cells(where, d)
        if d.origin not in AUTHORED_ORIGINS:
            E(f"{where}: origin {d.origin.value!r} is given only by a run of the record, never written into it; "
              f"use one of {sorted(o.value for o in AUTHORED_ORIGINS)}")
        texts = [d.printed] if d.printed is not None else list(d.table.values) if d.table is not None else []
        if d.figure is not None:
            fr = next((f for f in rec.figures if f.id == d.figure), None)
            if fr is None:
                E(f"{where}: refers to unknown figure reading {d.figure!r}")
            elif fr.y.quantity != d.quantity:
                E(f"{where}: measures {d.quantity!r} but figure {fr.id} reads {fr.y.quantity!r} on its y axis")
            elif not U.same_dimension(d.unit, fr.y.unit):
                E(f"{where}: unit {d.unit!r} does not fit figure {fr.id}'s y axis unit {fr.y.unit!r}")
        if d.table is not None:
            check_unit(where + " (index)", d.table.index_unit, d.table.index_quantity)
            texts += d.table.index
            if d.table.spread is not None:
                texts += d.table.spread
        for t in texts:
            try:
                P.parse(t)
            except P.PrintedError as e:
                E(f"{where}: {e}")
        if d.tuned_to and d.tuned_to not in ids:
            E(f"{where}: tuned_to refers to unknown {d.tuned_to!r}")
        # the kind of value (DECISIONS, Kind of value)
        if d.n is not None and d.n < 1:
            E(f"{where}: n is {d.n}")
        if d.stat == "single" and d.n is not None and d.n > 1:
            E(f"{where}: a single value cannot summarise n = {d.n}; say `stat: mean` or `median`")
        if d.spread is not None:
            try:
                nums = [P.parse(x).value for x in ([getattr(d.spread, d.spread.kind)] if d.spread.kind in ("sd", "sem")
                                                   else getattr(d.spread, d.spread.kind))]
            except P.PrintedError as e:
                E(f"{where}: spread: {e}")
            else:
                here = _value_or_none(d.printed)
                if len(nums) == 2 and nums[0] > nums[1]:
                    E(f"{where}: spread {d.spread.kind} runs from {nums[0]} down to {nums[1]}; give [lower, upper]")
                elif len(nums) == 2 and here is not None and not (nums[0] <= here <= nums[1]):
                    W(f"{where}: its {d.spread.kind} [{nums[0]}, {nums[1]}] does not hold the value {d.printed} "
                      f"(check the unit and the convention the spread is printed in)")
                if d.stat == "single" and d.spread.kind in ("sd", "sem"):
                    W(f"{where}: a single value with an {d.spread.kind}; say what the spread is over (`stat`, `n`)")
        fitted_to(where, d.fitted_to, d.id)
        if d.from_datum and not d.from_source:
            E(f"{where}: from_datum needs from_source")
        for k in d.conditions:
            if k not in quantities:
                W(f"{where}: condition {k!r} is not a declared quantity")

    data_by_id = {d.id: d for d in rec.data}
    linked: set[str] = set()
    for link in rec.cited:
        where = f"cited.yaml {link.datum}"
        d = data_by_id.get(link.datum)
        if d is None:
            E(f"{where}: no datum {link.datum!r} in this record")
        elif not d.from_source and not link.from_source:
            E(f"{where}: neither datum {link.datum} nor the link says which source it comes from (from_source)")
        elif d.from_source and link.from_source and d.from_source != link.from_source:
            E(f"{where}: data.yaml says it comes from {d.from_source!r}; a link may not contradict it")
        elif d.from_datum and d.from_datum != link.from_datum:
            E(f"{where}: data.yaml already says it is {d.from_datum!r}; a link may not contradict it")
        if link.datum in linked:
            E(f"{where}: linked twice")
        linked.add(link.datum)

    for a in rec.added:
        where = f"added {a.id}"
        check_unit(where, a.unit, a.quantity)
        fitted_to(where, a.fitted_to)
        for t in [a.printed, *a.alternatives]:
            try:
                P.parse(t)
            except P.PrintedError as e:
                E(f"{where}: {e}")
        if not a.alternatives:
            W(f"{where}: no alternatives; an added input that matters should be run both ways")

    # ---- figure readings -----------------------------------------------------
    from . import digitize as D

    for fr in rec.figures:
        where = f"figure {fr.id}"
        if page_lo is not None and not (page_lo <= fr.page <= page_hi):
            E(f"{where}: page {fr.page} is outside this source's pages {page_lo}-{page_hi}")
        if fr.mode == "code":
            if not fr.code:
                E(f"{where}: mode code needs `code`, the reading code's path in the record")
            elif not (lr.path / fr.code).is_file():
                E(f"{where}: its code {fr.code!r} was not found in the record")
        for name, ax in (("x", fr.x), ("y", fr.y)):
            check_unit(f"{where} {name} axis", ax.unit, ax.quantity)
            if fr.mode == "code" and not ax.marks:
                continue  # the code calibrates the axis itself
            try:
                marks = [(p, P.parse(t).value) for p, t in ax.marks]
                cal = D.Axis(ax.scale, marks)
            except (P.PrintedError, D.CalibrationError) as e:
                E(f"{where} {name} axis: {e}")
                continue
            if cal.residual_px > 1.5:
                E(f"{where} {name} axis: the marks do not lie on one {ax.scale} scale (misfit {cal.residual_px:.1f} px); "
                  f"a label is probably attached to the wrong tick")
            if len(ax.marks) < 3:
                W(f"{where} {name} axis: only two marks; add a third mark, so a mislabelled tick would be caught")
        if fr.error_bars is not None:
            if fr.mode == "curve":
                E(f"{where}: error bars are read on markers or bars, not on a curve")
            if fr.error_bars_citation is None:
                E(f"{where}: error bars are {fr.error_bars!r}; cite where the paper says what the error bars are "
                  f"(`error_bars_citation`), or use `unstated` with a citation saying they are not described")
            else:
                check_citation(f"{where} error bars", fr.error_bars_citation)
        if fr.mode == "curve" and not fr.at:
            E(f"{where}: a curve reading needs the x positions to read (`at`)")
        for t in fr.at:
            try:
                P.parse(t)
            except P.PrintedError as e:
                E(f"{where}: {e}")
        if fr.second_of is not None:
            first = next((f for f in rec.figures if f.id == fr.second_of), None)
            if first is None or first is fr:
                E(f"{where}: it is a second reading of {fr.second_of!r}, which is not another reading of this record")
            elif first.second_of is not None:
                E(f"{where}: it is a second reading of {fr.second_of!r}, itself a second reading; name the first")
            elif (first.x.quantity, first.y.quantity) != (fr.x.quantity, fr.y.quantity):
                E(f"{where}: a second reading reads the same quantities on the same axes as {fr.second_of!r}")
        elif not any(d.figure == fr.id for d in rec.data):
            W(f"{where}: no datum uses this reading")
    if rec.figures and lr.source_file() is None:
        # the PDF is never committed: the numbers saved by a build that read it stand in for it,
        # and a figure with neither is left out, not an error of the record (DECISIONS, Saved figure readings)
        from .engine import load_saved_readings, reading_recipe

        saved = load_saved_readings(lr)
        missing = sorted(fr.id for fr in rec.figures
                         if saved.get(fr.id, {}).get("recipe") != reading_recipe(lr, fr))
        msg = f"the source file {rec.source.file!r} was not found; figure readings use their saved numbers"
        if missing:
            msg += f", and {', '.join(missing)} (no saved reading for its recipe) {'is' if len(missing) == 1 else 'are'} left out"
        W(msg)

    differs = lr.source_differs()
    if differs and rec.figures:
        W(f"the source file {rec.source.file!r} is not the one this record was read from ({differs}): figure readings "
          f"({', '.join(f.id for f in rec.figures[:6])}{', ...' if len(rec.figures) > 6 else ''}) are not read from it; "
          f"fetch the pinned file (`boxgraph fetch`)")
    seen_requests = set()
    for rq in rec.reading_requests:
        where = f"reading request {rq.id}"
        if rq.id in seen_requests:
            E(f"{where}: listed twice")
        seen_requests.add(rq.id)
        if page_lo is not None and not (page_lo <= rq.page <= page_hi):
            E(f"{where}: page {rq.page} is outside this source's pages {page_lo}-{page_hi}")
        if rq.region is not None and (len(rq.region) != 4 or rq.region[0] >= rq.region[2] or rq.region[1] >= rq.region[3]):
            E(f"{where}: `region` is [x0, y0, x1, y1] with x0 < x1 and y0 < y1")
        if rq.second_of is not None and (rq.second_of == rq.id or not any(f.id == rq.second_of and f.second_of is None for f in rec.figures)):
            E(f"{where}: it asks for a second reading of {rq.second_of!r}, which is not a first reading of this record")

    # ---- models -------------------------------------------------------------
    question_about = {x for q in rec.questions for x in q.about}
    for m in rec.models:
        where = f"model {m.id}"
        check_citation(where, m.stated)
        fitted_to(where, m.fitted_to)
        for sym, port in {**m.inputs, **m.outputs}.items():
            check_unit(f"{where} port {sym}", port.unit, port.quantity)
            if (port.categories is not None) != (port.unit == CATEGORY):
                E(f"{where} port {sym}: a port that gives a label declares its `categories` and has unit {CATEGORY!r}")
            elif port.categories is not None and sym in m.inputs:
                E(f"{where} port {sym}: only an output may be a label")
        for b in m.built_from:
            if b not in ids or ids[b] != "model":
                E(f"{where}: built_from refers to unknown model {b!r}")
        if m.runnable:
            if m.id not in lr.model_code:
                E(f"{where}: runnable but has no model.py")
            else:  # a constant the paper prints belongs on the graph (DECISIONS, Printed constants in code)
                held = [(x, printed_numbers[x]) for x in code_constants(lr.model_code[m.id]) if x in printed_numbers]
                if held:
                    W(f"{where}: model.py holds {'; '.join(f'{x:g}, which the record prints as {who}' for x, who in held)}: "
                      f"make each an input of the model, so that the value is on the graph and can be varied")
        elif m.id not in question_about:
            E(f"{where}: cannot be made runnable, so it needs an open question about it saying why")
        for sym, port in sorted(m.outputs.items()):
            if port.range is not None or port.referent is not None:
                E(f"{where} port {sym}: a range or a referent belongs to an input")
        for sym, port in sorted(m.inputs.items()):  # ranges (DECISIONS, Ranges and referents): every bound cites a datum
            if port.range is None:
                continue
            ends = {}
            for end in ("lower", "upper"):
                b = getattr(port.range, end)
                if "/" in b.datum:
                    continue  # another record's value: resolved by the build
                ref = refs_here.get(b.datum)
                if ref is None:
                    E(f"{where} input {sym}: its {end} bound cites {b.datum!r}, which is not a datum or added input of this record")
                elif getattr(ref, "printed", None) is None:
                    E(f"{where} input {sym}: its {end} bound cites {b.datum!r}, which is not a single printed value")
                elif not U.same_dimension(ref.unit, port.unit):
                    E(f"{where} input {sym}: its {end} bound {b.datum!r} is in {ref.unit!r}, which does not fit the port's {port.unit!r}")
                else:
                    try:
                        ends[end] = bound_value(ref, end, port.unit)
                    except (P.PrintedError, U.UnitError) as e:
                        E(f"{where} input {sym}: its {end} bound {b.datum!r}: {e}")
            if len(ends) == 2 and not ends["lower"] < ends["upper"]:
                E(f"{where} input {sym}: its lower bound ({ends['lower']:g}) is not below its upper bound ({ends['upper']:g})")
            if port.range.scale == "log" and ends.get("lower", 1) <= 0:
                E(f"{where} input {sym}: a range on a log scale needs a lower bound above zero")
        if m.scheme is not None:
            for prob in scheme_problems(m.scheme):
                E(f"{where}: scheme: {prob}")
        if m.runnable and not any(r.model == m.id for r in rec.runs):
            W(f"{where}: never run")
        if m.stochastic and "seed" not in m.settings:
            E(f"{where}: a model with randomness needs a `seed` among its settings, so its runs can be repeated")
        if m.stochastic and not any(
            ref.run in {r.id for r in rec.runs if r.model == m.id} for ref in rec.refinements
        ):
            W(f"{where}: stochastic, but no run of it is refined")
        if m.variant_of is not None:
            base = next((x for x in rec.models if x.id == m.variant_of), None)
            if base is None or base.id == m.id or base.variant_of is not None:
                E(f"{where}: a variant of {m.variant_of!r}, which is not a printed model of this record")
            if not m.corrections:
                E(f"{where}: a variant needs its corrections (equation, change, evidence)")
        elif m.corrections:
            E(f"{where}: corrections belong to a variant: name the printed model it corrects in variant_of")
        for k, cr in enumerate(m.corrections):
            for f in ("equation", "change", "evidence"):
                if not str(getattr(cr, f) or "").strip():
                    E(f"{where}: correction {k + 1} needs its {f}")

    built = nx.DiGraph((m.id, b) for m in rec.models for b in m.built_from)
    cycles = {tuple(c[c.index(min(c)):] + c[:c.index(min(c))]) for c in nx.simple_cycles(built)}
    for c in sorted(cycles):
        E(f"model {c[0]}: built_from forms a cycle: {' -> '.join([*c, c[0]])}")

    # ---- runs, pipelines, comparisons, refinements ---------------------------
    from .pipelines import validate_pipeline

    node_ids = {k for k, v in ids.items() if v in ("datum", "added", "output")}
    model_ids = {m.id for m in rec.models}
    models_by_id = {m.id: m for m in rec.models}
    pipelines_by_id = {p.id: p for p in rec.pipelines}
    quantity_ids = {q.id for q in rec.quantities}
    # which nodes are curves: a table or figure datum, a swept run's outputs, a curve port's output
    is_curve = {d.id: d.table is not None or d.figure is not None for d in rec.data}
    for r in rec.runs:
        m = models_by_id.get(r.model) if r.model else None
        p = pipelines_by_id.get(r.pipeline) if r.pipeline else None
        if m is not None:
            for sym, port in m.outputs.items():
                oid = r.outputs.get(sym, f"{r.id}.{sym}")
                node_ids.add(oid)
                node_ids.add(f"{r.id}.{sym}")
                is_curve[oid] = bool(r.sweep) or port.curve is not None
        elif p is not None:
            for sym in p.outputs:
                oid = r.outputs.get(sym, f"{r.id}.{sym}")
                node_ids.add(oid)
                node_ids.add(f"{r.id}.{sym}")

    for pipe in rec.pipelines:
        for err in validate_pipeline(pipe, lr, node_ids, quantity_ids, check_unit):
            E(err)

    def check_curve_ports(where, m, inputs):
        for sym, vid in inputs.items():
            port = m.inputs.get(sym) if m else None
            if port is None or vid not in is_curve:
                continue
            if port.curve and not is_curve[vid]:
                E(f"{where}: input {sym} takes a curve; {vid} is a single value")
            elif not port.curve and is_curve[vid]:
                E(f"{where}: input {sym} takes one number; {vid} is a curve "
                  "(sweep over its x values, or give the model a curve port)")

    produced_by: dict[str, str] = {}
    for r in rec.runs:
        if bool(r.model) == bool(r.pipeline):
            E(f"run {r.id}: name exactly one of `model` or `pipeline`")
        elif r.model and r.model not in model_ids:
            E(f"run {r.id}: unknown model {r.model!r}")
        elif r.pipeline and r.pipeline not in pipelines_by_id:
            E(f"run {r.id}: unknown pipeline {r.pipeline!r}")
        for sym, vid in {**r.inputs, **r.sweep}.items():
            if vid not in node_ids:
                E(f"run {r.id}: input {sym} refers to unknown {vid!r}")
        check_curve_ports(f"run {r.id}", models_by_id.get(r.model) if r.model else None, r.inputs)
        m = models_by_id.get(r.model) if r.model else None
        p = pipelines_by_id.get(r.pipeline) if r.pipeline else None
        out_syms = list(m.outputs) if m else (list(p.outputs) if p else list(r.outputs))
        for sym in out_syms:
            produced_by[r.outputs.get(sym, f"{r.id}.{sym}")] = r.id
            produced_by[f"{r.id}.{sym}"] = r.id

    run_dag = nx.DiGraph()
    for r in rec.runs:
        run_dag.add_node(r.id)
        for vid in {**r.inputs, **r.sweep}.values():
            if vid in produced_by:
                run_dag.add_edge(produced_by[vid], r.id)
    run_cycles = {tuple(c[c.index(min(c)):] + c[:c.index(min(c))]) for c in nx.simple_cycles(run_dag)}
    for c in sorted(run_cycles):
        E(f"run {c[0]}: runs form a cycle: {' -> '.join([*c, c[0]])}")

    from .align import parse_max_shift

    def _check_align_x(where_: str, ax, index_unit: str | None = None) -> None:
        if ax is None:
            return
        if not (ax.basis or "").strip():
            E(f"{where_}: align_x needs a non-empty `basis`")
        if index_unit is not None:
            try:
                parse_max_shift(ax.max_shift, index_unit)
            except ValueError as e:
                E(f"{where_}: {e}")
        else:
            # Verify max_shift parses as a non-negative Pint quantity even when x unit lives in another record
            try:
                q = U.ureg.Quantity(U._clean(ax.max_shift))
                val = float(q) if isinstance(q, (int, float)) else float(q.magnitude)
                if val < 0:
                    E(f"{where_}: align_x max_shift must be non-negative (got {ax.max_shift!r})")
            except Exception as e:  # noqa: BLE001
                E(f"{where_}: align_x max_shift {ax.max_shift!r} cannot be parsed: {e}")

    figs_by_id = {f.id: f for f in rec.figures}
    for c in rec.comparisons:
        for side in (c.computed, c.printed):
            if side not in node_ids:
                E(f"comparison {c.id}: refers to unknown {side!r}")
        if c.align_x is not None:
            pd = data_by_id.get(c.printed)
            idx_u = (
                pd.table.index_unit if (pd and pd.table is not None)
                else (figs_by_id[pd.figure].x.unit if (pd and pd.figure in figs_by_id) else None)
            )
            if pd is not None and pd.table is None and pd.figure is None:
                E(f"comparison {c.id}: align_x applies only to curve comparisons, not scalar {c.printed!r}")
            else:
                _check_align_x(f"comparison {c.id}", c.align_x, idx_u)
    # ---- models against another record's measurements --------------------------
    seen_v: set[str] = set()

    def _check_ext_ref(where_: str, field_name: str, ref: str) -> None:
        if ref.count("/") != 1 or ref.split("/")[0] in ("", rec.source.id) or not ref.split("/")[1]:
            E(f"{where_}: {field_name} must name a datum of another record, as '<record>/<datum>' (got {ref!r})")

    for v in rec.validations:
        where = f"validation {v.id}"
        if v.id in seen_v or v.id in {c.id for c in rec.comparisons}:
            E(f"{where}: id used twice")
        seen_v.add(v.id)
        if not v.basis.strip():
            E(f"{where}: say why the model is expected to predict the measurement (basis)")
        if v.purpose not in (ComparisonPurpose.validation, ComparisonPurpose.fit_quality, ComparisonPurpose.prediction):
            E(f"{where}: purpose must be validation, fit_quality, or prediction")
        if bool(v.model) == bool(v.pipeline):
            E(f"{where}: name exactly one of `model` or `pipeline`")
            continue
        is_contrast = (
            v.baseline is not None
            or v.perturbed is not None
            or bool(v.baseline_settings)
            or bool(v.perturbed_settings)
            or v.operator is not None
        )
        m = models_by_id.get(v.model) if v.model else None
        p = pipelines_by_id.get(v.pipeline) if v.pipeline else None
        if v.model and m is None:
            E(f"{where}: unknown model {v.model!r}")
        if v.pipeline and p is None:
            E(f"{where}: unknown pipeline {v.pipeline!r}")
        expected_inputs = set(m.inputs) if m is not None else (set(p.inputs) if p is not None else None)
        expected_outputs = set(m.outputs) if m is not None else (set(p.outputs) if p is not None else None)
        expected_settings = set(m.settings) if m is not None else set()

        def _check_input_ref(sym_: str, vid_: object, where_: str = where) -> None:
            if not isinstance(vid_, str):
                E(f"{where_}: input {sym_} must name a datum or added id (got {vid_!r})")
                return
            if "/" not in vid_ and vid_ not in node_ids:
                E(f"{where_}: input {sym_} refers to unknown {vid_!r}")

        if is_contrast:
            if v.perturbed is None and not v.perturbed_settings:
                E(f"{where}: a paired contrast needs `perturbed` (or `perturbed_settings`)")
            if v.operator is None and (not v.targets or any(t.operator is None for t in v.targets)):
                E(f"{where}: a paired contrast needs `operator` (ratio, difference, relative_change, sign, or invariance)")
            base_in: dict[str, object] = dict(v.inputs)
            if v.baseline:
                for k, val in v.baseline.items():
                    if expected_inputs is not None and k in expected_inputs:
                        base_in[k] = val
                    elif k in expected_settings:
                        continue
                    elif expected_inputs is not None:
                        E(f"{where}: baseline key {k!r} is neither an input nor a setting")
                    else:
                        base_in[k] = val
            if v.perturbed:
                for k, val in v.perturbed.items():
                    if expected_inputs is not None and k in expected_inputs:
                        _check_input_ref(k, val)
                    elif k in expected_settings:
                        continue
                    elif expected_inputs is not None:
                        E(f"{where}: perturbed key {k!r} is neither an input nor a setting")
            if expected_inputs is not None:
                given = set(base_in) | set(v.sweep)
                missing, unknown = sorted(expected_inputs - given), sorted(given - expected_inputs)
                if missing or unknown:
                    E(f"{where}: baseline inputs do not match: missing {missing}, unknown {unknown}")
            for sym, vid in {**base_in, **v.sweep}.items():
                _check_input_ref(sym, vid)
            if m is not None:
                check_curve_ports(where, m, {s: i for s, i in base_in.items() if isinstance(i, str) and "/" not in i})
                if v.perturbed:
                    pert_in = {s: i for s, i in v.perturbed.items() if s in m.inputs and isinstance(i, str) and "/" not in i}
                    check_curve_ports(where, m, pert_in)
        else:
            if expected_inputs is not None:
                given = set(v.inputs) | set(v.sweep)
                missing, unknown = sorted(expected_inputs - given), sorted(given - expected_inputs)
                if missing or unknown:
                    target_name = f"model {m.id}" if m is not None else f"pipeline {p.id}"
                    E(f"{where}: inputs do not match {target_name}: missing {missing}, unknown {unknown}")
            for sym, vid in {**v.inputs, **v.sweep}.items():
                _check_input_ref(sym, vid)
            if m is not None:
                check_curve_ports(where, m, {s: i for s, i in v.inputs.items() if "/" not in i})

        # Outputs and targets
        if v.targets:
            for idx_t, t in enumerate(v.targets):
                t_where = f"{where} target[{idx_t}] ({t.output})"
                if expected_outputs is not None and t.output not in expected_outputs:
                    E(f"{t_where}: unknown output {t.output!r}")
                if (t.baseline_against is None) != (t.perturbed_against is None):
                    E(f"{t_where}: baseline_against and perturbed_against must be given together")
                if t.against is not None:
                    _check_ext_ref(t_where, "against", t.against)
                if t.baseline_against is not None:
                    _check_ext_ref(t_where, "baseline_against", t.baseline_against)
                if t.perturbed_against is not None:
                    _check_ext_ref(t_where, "perturbed_against", t.perturbed_against)
                if t.tolerance is not None:
                    try:
                        parse_tolerance(t.tolerance)
                    except ValueError as e:
                        E(f"{t_where}: {e}")
                if t.align_x is not None:
                    port = m.outputs.get(t.output) if m is not None else None
                    idx_u = port.curve.unit if (port and port.curve) else None
                    _check_align_x(t_where, t.align_x, idx_u)
                if v.purpose != ComparisonPurpose.prediction:
                    if t.against is None and t.baseline_against is None and t.expected_sign is None:
                        E(f"{t_where}: needs against, (baseline_against & perturbed_against), or expected_sign")
        else:
            if not v.output:
                E(f"{where}: needs `output` (or a non-empty `targets` list)")
            elif expected_outputs is not None and v.output not in expected_outputs:
                target_name = f"model {m.id}" if m is not None else f"pipeline {p.id}"
                E(f"{where}: {target_name} has no output {v.output!r}")
            if (v.baseline_against is None) != (v.perturbed_against is None):
                E(f"{where}: baseline_against and perturbed_against must be given together")
            if v.against is not None:
                _check_ext_ref(where, "against", v.against)
            if v.baseline_against is not None:
                _check_ext_ref(where, "baseline_against", v.baseline_against)
            if v.perturbed_against is not None:
                _check_ext_ref(where, "perturbed_against", v.perturbed_against)
            if v.tolerance is not None:
                try:
                    parse_tolerance(v.tolerance)
                except ValueError as e:
                    E(f"{where}: {e}")
            if v.align_x is not None:
                port = m.outputs.get(v.output) if (m is not None and v.output) else None
                idx_u = port.curve.unit if (port and port.curve) else None
                _check_align_x(where, v.align_x, idx_u)
            if v.purpose != ComparisonPurpose.prediction:
                if v.against is None and v.baseline_against is None and v.expected_sign is None:
                    E(f"{where}: against must name a datum of another record, as '<record>/<datum>' (or supply baseline_against/perturbed_against or expected_sign)")

        for there, here in v.quantities.items():
            if there.count("/") != 1:
                E(f"{where}: quantities: {there!r} must be '<record>/<quantity>'")
            if here not in quantity_ids:
                E(f"{where}: quantities: {here!r} is not a quantity of this record")

    run_ids = {r.id for r in rec.runs}
    for ref in rec.refinements:
        if ref.run not in run_ids:
            E(f"refinement {ref.id}: unknown run {ref.run!r}")
        if not ref.tolerance_basis:
            E(f"refinement {ref.id}: the tolerance needs a stated basis")
        if len(ref.factors) < 2 or 1 not in ref.factors:
            E(f"refinement {ref.id}: needs at least two factors, one of them 1 (the paper's own setting); "
              f"got {ref.factors}")
        try:
            parse_tolerance(ref.tolerance)
        except ValueError as e:
            E(f"refinement {ref.id}: {e}")

    compared = {c.printed for c in rec.comparisons} | {c.computed for c in rec.comparisons}
    for d in rec.data:
        if d.origin in (Origin.predicted, Origin.derived) and d.id not in compared:
            W(f"datum {d.id}: a result the paper printed but is never compared with a run")
    if not any(c.purpose == ComparisonPurpose.reproduction for c in rec.comparisons) and rec.models:
        W("no reproduction comparisons: nothing in this paper is checked against itself")

    # ---- causes: a miss may name the question or the corrected model that explains it ---------------
    cause_ids = {q.id for q in rec.questions} | {m.id for m in rec.models if m.corrections}
    for what, items in (("comparison", rec.comparisons), ("validation", rec.validations)):
        for c in items:
            if c.explained_by and c.explained_by not in cause_ids:
                E(f"{what} {c.id}: explained_by {c.explained_by!r} is neither a question nor a model with corrections")

    # ---- questions, references, relations ------------------------------------
    known = set(ids) | {q.id for q in rec.quantities} | {f"quantity:{q.id}" for q in rec.quantities}
    for q in rec.questions:
        for a in q.about:
            if a not in known and "/" not in a:
                E(f"question {q.id}: about unknown {a!r}")
        if q.citation:
            check_citation(f"question {q.id}", q.citation)
    for rel in rec.relations:
        for side in (rel.a, rel.b):
            if "/" not in side:
                E(f"relation {rel.id}: model ids must be global '<source>/<model>', got {side!r}")
        if rel.citation:
            check_citation(f"relation {rel.id}", rel.citation)

    # ---- every model that can run does run -----------------------------------
    if run and not rep.errors:
        builder = Builder(lr, cache_dir=cache_dir)
        b = builder.build()
        for p in b.problems:
            E(p)
        for w in b.warnings:
            W(w)
        # a model's two code paths may not drift apart (DECISIONS, Running a model from the command line)
        for r in sorted(rec.runs, key=lambda r: r.id):
            if r.id in b.runs and b.runs[r.id].ok:
                differs = builder.check_batch(r)
                if differs:
                    E(f"run {r.id}: {differs}")
    return rep


def validate_path(path: str | Path, run: bool = True, cache_dir: Path | None = None) -> Report:
    try:
        lr = load_record(path)
    except RecordLoadError as e:
        rep = Report(source=Path(path).name)
        rep.errors.append(str(e))
        return rep
    return validate(lr, run=run, cache_dir=cache_dir)
