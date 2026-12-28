"""Lists the build derives for a reader or a reviewer (DECISIONS, Parameter lineage tables; Sources with no
tested link; Review queue; Query and search). Each is read from the records and the build's own results:
nothing here judges anything, and nothing here knows a field.
"""

from __future__ import annotations

import math

import networkx as nx

from . import precision as P
from . import units as U
from .store import LoadedRecord


def _src(gid: str) -> str:
    return gid.split("/", 1)[0]


# --------------------------------------------------------------------------
# Parameter lineage: every value of a canonical quantity, and which are one value passed along
# --------------------------------------------------------------------------


def _same_number(a: dict, b: dict) -> bool:
    try:
        pa, pb = P.parse(a["printed"]), P.parse(b["printed"])
        if "range" in (pa.how, pb.how):  # a range is not a value: its midpoint is nobody's number
            return False
        x, y = pa.value, U.convert(pb.value, b["unit"], a["unit"])
    except (P.PrintedError, U.UnitError, TypeError):
        return False
    return math.isclose(x, y, rel_tol=1e-12, abs_tol=0.0)


def parameter_lineage(coverage: dict, cited: list[dict]) -> list[dict]:
    """For each canonical quantity with values: the values, the pairs joined by a citation or by being
    printed identically in two records, and, among the identical ones, those with no citation between
    them: candidates for a link nobody has entered."""
    said = set()
    for c in cited:
        if c.get("from_datum"):
            said.add(frozenset((c["datum"], f"{c.get('cited_record', c['from_source'])}/{c['from_datum']}")))
    out = []
    for c in coverage.get("canonical") or []:
        if not c["values"]:
            continue
        ids = {v["datum"] for v in c["values"]}
        joined = [{"a": a, "b": b, "how": "cited"} for a, b in sorted(tuple(sorted(p)) for p in said if p <= ids and len(p) == 2)]
        scalars = [v for v in c["values"] if v["kind"] == "value" and v["printed"] is not None]
        candidates = []
        for i, a in enumerate(scalars):
            for b in scalars[i + 1:]:
                if a["record"] == b["record"] or not _same_number(a, b):
                    continue
                if frozenset((a["datum"], b["datum"])) in said:
                    continue
                joined.append({"a": a["datum"], "b": b["datum"], "how": "identical"})
                candidates.append({"a": a["datum"], "b": b["datum"], "printed": a["printed"], "unit": a["unit"]})
        out.append({"quantity": c["id"], "name": c["name"], "group": c["group"], "values": c["values"],
                    "joined": sorted(joined, key=lambda j: (j["a"], j["b"])), "candidates": candidates})
    return out


# --------------------------------------------------------------------------
# Sources with no tested link, and why
# --------------------------------------------------------------------------

NOT_SAID = "not said"


def unlinked(records: dict[str, LoadedRecord], sound: set[str], relations: list[dict], validations: list[dict],
             cited: list[dict]) -> dict:
    """The sound sources no test joins to another source, each with what its record says of the links it
    declined to enter, grouped by cause. A tested link is a relation that was tested, a validation that was
    checked or a cited value that was checked, between two sources of the build."""
    linked: set[str] = set()

    def link(a: str, b: str) -> None:
        if a != b and a in sound and b in sound:
            linked.update((a, b))

    for r in relations:
        if r.get("status") in ("verified", "refuted"):
            link(_src(r["a"]), _src(r["b"]))
    for v in validations:
        if v.get("status") == "checked":
            for t in [v, *(v.get("target_results") or [])]:
                for k in ("against", "baseline_against", "perturbed_against"):
                    if isinstance(t.get(k), str) and "/" in t[k]:
                        link(v["record"], _src(t[k]))
    for c in cited:
        if c.get("status") == "checked":
            link(_src(c["datum"]), c.get("cited_record", c["from_source"]))
    sources, by_cause = [], {}
    for sid in sorted(sound - linked):
        declined = [d.model_dump(mode="json", by_alias=True, exclude_none=True) for d in records[sid].record.declined]
        causes = sorted({d["cause"] for d in declined}) or [NOT_SAID]
        sources.append({"record": sid, "declined": declined, "causes": causes})
        for c in causes:
            by_cause.setdefault(c, []).append(sid)
    return {"sources": sources, "by_cause": dict(sorted(by_cause.items()))}


# --------------------------------------------------------------------------
# The review queue
# --------------------------------------------------------------------------

_ORDER = {"possible_error": 0, "refuted_relation": 1, "cycle_imbalance": 2, "readings_disagree": 3, "unexplained_difference": 4, "unexplained_miss": 5}


def review_queue(records: dict[str, LoadedRecord], sound: set[str], papers: dict, validations: list[dict],
                 findings: list[dict], causes: list[dict], G: nx.DiGraph) -> list[dict]:
    """What is most worth a person's time, most first: open possible errors and unexplained differences,
    stated relations the test refutes, and misses no question or correction explains, ranked by how many
    records and verdicts rest on each. A question a person has reviewed is not in it."""
    verdict_nodes = {f"{sid}/{c.id}" for sid in sound for c in records[sid].record.comparisons} | {v["id"] for v in validations}
    run_nodes = {f"{sid}/{r.id}" for sid in sound for r in records[sid].record.runs}
    members = {c["cause"]: set(c["members"]) for c in causes}
    explained = set().union(*members.values()) if members else set()

    def rests(nodes: list[str], extra: set[str] = frozenset()) -> tuple[list[str], list[str]]:
        down = set(extra)
        for n in nodes:
            if n in G:
                down |= nx.descendants(G, n) | ({n} & verdict_nodes)
        return sorted(down & verdict_nodes), sorted(down & run_nodes)

    def entry(id_, kind, sid, text, verdicts, runs, page=None, quote=None):
        return {"id": id_, "kind": kind, "record": sid, "text": text, "page": page, "quote": quote, "runs": runs[:5],
                "verdicts": len(verdicts), "records": len({_src(v) for v in verdicts}), "rests_on_it": verdicts[:20],
                "_all": verdicts}

    out = []
    for sid in sorted(sound):
        rec = records[sid].record
        data = {d.id: d for d in rec.data}
        for q in rec.questions:
            if not q.is_open or q.kind.value not in ("possible_error", "unexplained_difference"):
                continue
            nodes = [a if "/" in a else f"{sid}/{a}" for a in q.about]
            verdicts, runs = rests(nodes, members.get(f"{sid}/{q.id}", set()))
            cite = q.citation or next((data[a].citation for a in q.about if a in data), None)
            out.append(entry(f"{sid}/{q.id}", q.kind.value, sid, q.text, verdicts, runs,
                             cite.page if cite else None, cite.quote if cite else None))
    for f in findings:
        if f["kind"] in ("refuted_relation", "cycle_imbalance", "readings_disagree"):
            verdicts, runs = rests(list(f.get("trace") or []))
            out.append(entry(f["subject"], f["kind"], f["source"], f["detail"], verdicts, runs, f.get("page"), f.get("quote")))
    misses = [(sid, f"{sid}/{v['comparison']}", v) for sid in sorted(sound) for v in papers[sid]["verdicts"]]
    misses += [(v["record"], v["id"], v) for v in validations]
    asked = {x for e in out for x in e["_all"]}  # verdicts an open question or a refuted relation already covers
    for sid, vid, v in misses:
        if v.get("verdict") != "not reproduced" or vid in explained or vid in asked:
            continue
        verdicts, runs = rests([vid])
        verdicts = [x for x in verdicts if x != vid]
        up = sorted(nx.ancestors(G, vid) & run_nodes) if vid in G else []
        out.append(entry(vid, "unexplained_miss", sid, "not reproduced, and no question or corrected model explains it",
                         verdicts, up, v.get("page"), v.get("quote")))
    out.sort(key=lambda e: (-e["records"], -e["verdicts"], _ORDER[e["kind"]], e["id"]))
    for i, e in enumerate(out, 1):
        e["rank"] = i
        del e["_all"]
    return out


def render_review_queue(queue: list[dict]) -> str:
    lines = ["# Review queue", "",
             "What is most worth a person's time, most first. A question leaves this list when its record says a "
             "person reviewed it (`status`, `reviewed_by`, `reviewed_on`).", ""]
    for e in queue:
        where = f" (p. {e['page']})" if e.get("page") is not None else ""
        lines.append(f"{e['rank']}. **{e['id']}** [{e['kind'].replace('_', ' ')}]{where}: {e['text']}")
        lines.append(f"   - rests on it: {e['verdicts']} verdicts in {e['records']} records"
                     + (f"; runs: {', '.join(e['runs'])}" if e["runs"] else ""))
        if e.get("quote"):
            lines.append(f"   - quote: \"{e['quote']}\"")
    return "\n".join(lines) + "\n"


# --------------------------------------------------------------------------
# Query and search over a built synthesis
# --------------------------------------------------------------------------


def relative_miss(v: dict) -> float | None:
    """The size of a verdict's miss as a fraction of the printed value: of a scalar, or the largest of a curve."""
    m = v.get("miss") or {}
    for k in ("relative", "max_relative"):
        if isinstance(m.get(k), (int, float)):
            return abs(m[k])
    if isinstance(m.get("ratio"), (int, float)):  # a value on a log scale: how far the ratio is from one
        return abs(m["ratio"] - 1)
    return v.get("relative_difference") if isinstance(v.get("relative_difference"), (int, float)) else None


def query_values(syn: dict, quantity: str) -> list[dict]:
    """Every value of a canonical quantity, with its source and page."""
    for c in (syn.get("quantities") or {}).get("canonical") or []:
        if c["id"] == quantity:
            return sorted(c["values"], key=lambda v: v["datum"])
    raise KeyError(quantity)


def query_verdicts(syn: dict, purpose: str | None = None, verdict: str | None = None, min_miss: float | None = None) -> list[dict]:
    rows = []
    for sid, p in sorted(syn["papers"].items()):
        for v in p.get("verdicts") or []:
            rows.append({"id": f"{sid}/{v['comparison']}", "kind": "comparison", "record": sid, "purpose": v["purpose"],
                         "verdict": v["verdict"], "computed": v.get("computed_value"), "printed": v.get("printed_text"),
                         "relative_miss": relative_miss(v), "page": v.get("page")})
    for v in syn.get("validations") or []:
        rows.append({"id": v["id"], "kind": "validation", "record": v.get("record"), "purpose": v.get("purpose"),
                     "verdict": v.get("verdict"), "computed": v.get("computed_value"), "printed": v.get("printed_text"),
                     "relative_miss": relative_miss(v), "page": None})
    if purpose is not None:
        rows = [r for r in rows if (r["purpose"] or "").split(",")[0] == purpose]
    if verdict is not None:
        rows = [r for r in rows if r["verdict"] == verdict]
    if min_miss is not None:
        rows = [r for r in rows if r["relative_miss"] is not None and r["relative_miss"] >= min_miss]
        rows.sort(key=lambda r: (-r["relative_miss"], r["id"]))
    else:
        rows.sort(key=lambda r: r["id"])
    return rows


def query_findings(syn: dict, kind: str | None = None) -> list[dict]:
    return [f for f in syn.get("findings") or [] if kind is None or f["kind"] == kind]


def search_index(syn: dict) -> list[dict]:
    """One entry for each source, model and question of the build: what a text search looks through."""
    out = []
    for sid, p in sorted(syn["papers"].items()):
        authors = p.get("authors")
        authors = ", ".join(map(str, authors)) if isinstance(authors, list) else authors
        out.append({"kind": "source", "id": sid, "source": sid,
                    "text": " ".join(str(x) for x in (sid, p.get("title"), authors, p.get("year"), p.get("venue")) if x)})
        for mid, m in sorted((p.get("models") or {}).items()):
            out.append({"kind": "model", "id": f"{sid}/{mid}", "source": sid,
                        "text": " ".join(str(x) for x in (mid, m.get("name"), m.get("equation")) if x)})
        for q in p.get("questions") or []:
            out.append({"kind": "question", "id": f"{sid}/{q['id']}", "source": sid,
                        "text": " ".join(str(x) for x in (q["id"], q.get("kind"), q.get("text")) if x)})
    return out


def search(syn: dict, text: str) -> list[dict]:
    """The sources, models and questions whose text holds every word asked for."""
    words = text.lower().split()
    return [e for e in search_index(syn) if all(w in e["text"].lower() for w in words)]
