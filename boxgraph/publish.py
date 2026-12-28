"""Publishing a build: the overview page with the Synthesis it was built from.

A reader, or an agent, can then load every verdict of a corpus without installing or running the
engine (DECISIONS, Published products). A partial build is never published.
"""

from __future__ import annotations

import csv
import json
import shutil
import subprocess
from pathlib import Path

from . import __version__
from .report import miss_size, miss_text


class PartialBuild(RuntimeError):
    pass


def _commit(records: Path | None) -> dict:
    """The git commit of the records, and whether they had uncommitted changes; None where git does not say."""
    out = {"commit": None, "uncommitted_changes": None}
    if records is None:
        return out
    try:
        head = subprocess.run(["git", "-C", str(records), "rev-parse", "HEAD"], capture_output=True, text=True, timeout=30)
        if head.returncode != 0:
            return out
        dirty = subprocess.run(["git", "-C", str(records), "status", "--porcelain", "--", "."], capture_output=True,
                               text=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return out
    return {"commit": head.stdout.strip(), "uncommitted_changes": bool(dirty.stdout.strip()) if dirty.returncode == 0 else None}


def _cell(x) -> str:
    return "" if x is None else " ".join(str(x).split())


def findings_table(syn: dict) -> list[dict]:
    return [{"kind": f["kind"], "subject": f["subject"], "source": f.get("source"), "page": f.get("page"),
             "detail": f.get("detail"), "trace": " ".join(f.get("trace") or []),
             "implicates": " ".join(f.get("implicates") or [])} for f in syn.get("findings") or []]


def verdicts_table(syn: dict) -> list[dict]:
    """Every comparison of every record and every validation, one row each, with the size of its miss."""
    rows = []
    for sid, p in sorted((syn.get("papers") or {}).items()):
        for v in p.get("verdicts") or []:
            rows.append({"record": sid, "id": f"{sid}/{v['comparison']}", "kind": "comparison", "purpose": v.get("purpose"),
                         "model": None, "against": f"{sid}/{v['printed']}", "status": "error" if v.get("error") else "checked",
                         "verdict": v.get("verdict"), "miss": miss_text(v.get("miss")), "miss_size": miss_size(v.get("miss")),
                         "page": v.get("page")})
    for v in sorted(syn.get("validations") or [], key=lambda v: v["id"]):
        rows.append({"record": v.get("record"), "id": v["id"], "kind": "validation", "purpose": v.get("purpose"),
                     "model": v.get("model"), "against": v.get("against"), "status": v.get("status"),
                     "verdict": v.get("verdict"), "miss": miss_text(v.get("miss")), "miss_size": miss_size(v.get("miss")),
                     "page": None})
    return rows


def _write_tsv(path: Path, rows: list[dict], columns: list[str]) -> None:
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=columns, delimiter="\t", lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: _cell(r.get(k)) for k in columns})


def publish(build: Path, site: Path, records: Path | None = None) -> list[str]:
    """Copy build/overview to `site`, with synthesis.json, report.md, findings.tsv, verdicts.tsv and
    built_from.json (the records' commit and digests). Raises PartialBuild, writing nothing, when
    the build skipped anything."""
    syn = json.loads((build / "synthesis.json").read_text())
    b = syn.get("build") or {}
    if b.get("partial"):
        units = ", ".join(f"{x['kind']} {x['unit']}" for x in (b.get("skipped") or [])[:5])
        more = len(b.get("skipped") or []) - 5
        raise PartialBuild(f"the build is partial ({b.get('why')}): it skipped {units}"
                           + (f" and {more} more" if more > 0 else "") + ". Build again without a budget.")
    site.mkdir(parents=True, exist_ok=True)
    if (site / "img").exists():
        shutil.rmtree(site / "img")
    shutil.copytree(build / "overview", site, dirs_exist_ok=True)
    (site / "synthesis.json").write_text(json.dumps(syn, sort_keys=True, separators=(",", ":")))
    shutil.copyfile(build / "report.md", site / "report.md")
    _write_tsv(site / "findings.tsv", findings_table(syn), ["kind", "subject", "source", "page", "detail", "trace", "implicates"])
    _write_tsv(site / "verdicts.tsv", verdicts_table(syn),
               ["record", "id", "kind", "purpose", "model", "against", "status", "verdict", "miss", "miss_size", "page"])
    info = {"boxgraph": __version__, **_commit(records),
            "records": {sid: p.get("digest") for sid, p in sorted((syn.get("papers") or {}).items())},
            "counts": {"records": len(syn.get("papers") or {}), "findings": len(syn.get("findings") or []),
                       "validations": len(syn.get("validations") or []), "relations": len(syn.get("relations") or [])}}
    (site / "built_from.json").write_text(json.dumps(info, indent=1, sort_keys=True) + "\n")
    return sorted(p.name for p in site.iterdir())
