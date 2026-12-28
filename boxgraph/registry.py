"""The quantity registry of a corpus (DECISIONS, Quantity registry).

`corpora/<name>/quantities.yaml`, beside the records folder, lists the canonical quantities of a
field: what each is, the group it belongs to, and the conditions a value of it must name. A record
quantity maps to one (`canonical`) or says it has none (`canonical_none`). The mechanism is here;
which quantities a field has is the corpus's content, never this package's (principle 12).
"""

from __future__ import annotations

from . import units as U
from .schema import CanonicalQuantity
from .store import LoadedRecord

Registry = dict[str, CanonicalQuantity]


def canon_map(lr: LoadedRecord) -> dict[str, str]:
    """record quantity id -> canonical id, for the quantities that name one."""
    return {q.id: q.canonical for q in lr.record.quantities if q.canonical}


def canonical_conditions(conditions: dict[str, str], canon: dict[str, str], reg: Registry) -> dict[str, str]:
    """A value's conditions under canonical ids where their quantities map (or already are canonical ids);
    under the record's own ids otherwise."""
    return dict(sorted((canon.get(k, k), v) for k, v in conditions.items()))


def missing_required(quantity: str, conditions: dict[str, str], canon: dict[str, str], reg: Registry) -> list[str]:
    """The conditions a value's canonical quantity requires that the value does not name."""
    c = reg.get(canon.get(quantity, ""))
    if c is None:
        return []
    named = set(canonical_conditions(conditions, canon, reg))
    return [r for r in c.requires if r not in named]


def one_sided(quantity: str, a: dict[str, str], b: dict[str, str], canon: dict[str, str], reg: Registry) -> list[str]:
    """The required conditions of a compared quantity that exactly one of the two sides names."""
    c = reg.get(canon.get(quantity, ""))
    if c is None:
        return []
    na, nb = set(canonical_conditions(a, canon, reg)), set(canonical_conditions(b, canon, reg))
    return [r for r in c.requires if (r in na) != (r in nb)]


def check_record(lr: LoadedRecord, reg: Registry | None) -> tuple[list[str], list[str]]:
    """(errors, warnings) of one record against its corpus's registry."""
    errors, warnings = [], []
    rec = lr.record
    if reg is None:
        named = sorted(q.id for q in rec.quantities if q.canonical)
        if named:
            warnings.append(f"quantities name canonical ids, but the corpus has no quantities.yaml: {', '.join(named)}")
        return errors, warnings
    for cid, c in sorted(reg.items()):
        for r in c.requires:
            if r not in reg:
                warnings.append(f"registry: {cid} requires {r!r}, which the registry does not hold")
    unmapped = []
    for q in rec.quantities:
        if q.canonical is None:
            if q.canonical_none is None:
                unmapped.append(q.id)
            continue
        c = reg.get(q.canonical)
        if c is None:
            errors.append(f"quantity {q.id}: canonical {q.canonical!r} is not in the corpus registry")
        elif c.dimension is not None:
            try:
                same = U.parse_dimension(q.dimension) == U.parse_dimension(c.dimension)
            except U.UnitError:
                continue  # an unreadable dimension is reported where dimensions are checked
            if not same:
                errors.append(f"quantity {q.id}: dimension {q.dimension!r} is not that of its canonical quantity "
                              f"{q.canonical!r} ({c.dimension!r})")
    if unmapped:
        warnings.append(f"{len(unmapped)} of {len(rec.quantities)} quantities are not mapped to the corpus registry "
                        f"(give each `canonical`, or `canonical_none` with the reason): {', '.join(sorted(unmapped))}")
    canon = canon_map(lr)
    for kind, items in (("datum", rec.data), ("added", rec.added)):
        for d in items:
            miss = missing_required(d.quantity, d.conditions, canon, reg)
            if miss:
                warnings.append(f"{kind} {d.id}: quantity {d.quantity} ({canon[d.quantity]}) requires condition "
                                f"{', '.join(miss)}, which it does not name")
    return errors, warnings


def coverage(records: dict[str, LoadedRecord], reg: Registry | None) -> dict:
    """What the registry covers, across records: every value of each canonical quantity with its source,
    the record quantities that are not mapped, and the values that lack a required condition."""
    out = {"registry": reg is not None, "mapped": 0, "declared_none": 0, "canonical": [], "unmapped": [],
           "missing_conditions": [], "mixed_kinds": []}
    if reg is None:
        return out
    values: dict[str, list[dict]] = {cid: [] for cid in reg}
    for sid in sorted(records):
        lr = records[sid]
        canon = canon_map(lr)
        count: dict[str, int] = {}
        for d in lr.record.data:
            count[d.quantity] = count.get(d.quantity, 0) + 1
            cid = canon.get(d.quantity)
            if cid not in reg:
                continue
            values[cid].append({
                "datum": f"{sid}/{d.id}", "record": sid, "quantity": d.quantity, "printed": d.printed, "unit": d.unit,
                "kind": "table" if d.table is not None else "figure" if d.figure else "label" if d.category is not None else "value",
                "origin": d.origin.value, "conditions": canonical_conditions(d.conditions, canon, reg),
                "page": d.citation.page, "from_source": d.from_source,
                "stat": d.stat, "n": d.n, "spread": d.spread.model_dump(exclude_none=True) if d.spread else None,
                "specimen": d.specimen})
            miss = missing_required(d.quantity, d.conditions, canon, reg)
            if miss:
                out["missing_conditions"].append({"datum": f"{sid}/{d.id}", "quantity": cid, "requires": miss})
        for q in lr.record.quantities:
            if q.canonical in reg:
                out["mapped"] += 1
            elif q.canonical_none is not None:
                out["declared_none"] += 1
            elif q.canonical is None:
                out["unmapped"].append({"record": sid, "quantity": q.id, "data": count.get(q.id, 0)})
    out["canonical"] = [{"id": cid, "name": c.name, "group": c.group, "requires": list(c.requires),
                         "values": sorted(values[cid], key=lambda v: v["datum"])} for cid, c in sorted(reg.items())]
    for c in out["canonical"]:  # a mean of many and one specimen's value are not the same kind of number
        kinds: dict[str, int] = {}
        for v in c["values"]:
            if v["kind"] == "value":
                kinds[v["stat"] or "unstated"] = kinds.get(v["stat"] or "unstated", 0) + 1
        if len(set(kinds) - {"unstated"}) > 1:
            out["mixed_kinds"].append({"quantity": c["id"], "kinds": dict(sorted(kinds.items()))})
    return out
