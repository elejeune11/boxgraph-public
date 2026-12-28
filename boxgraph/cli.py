"""boxgraph: validate records, build the Synthesis, write the report.

  boxgraph validate RECORD [RECORD ...]   check soundness; exit 1 if any is not sound
  boxgraph build RECORDS --out BUILD [--workers N] [--budget MINUTES] [--profile]
                                          build every record, the atlas and the Synthesis; prints its plan
                                          and its progress, and marks a build that skipped anything partial
  boxgraph publish BUILD SITE [--records RECORDS]
                                          copy a finished build's overview to a site, with synthesis.json,
                                          report.md and flat tables; refuses a partial build
  boxgraph ingest PDF --id ID [--pages A-B] --records RECORDS
                                          extract per-page text (and images) for a new source
  boxgraph figure page PDF PAGE --out PNG  a page with a pixel ruler, to choose a figure's crop
  boxgraph figure axes PDF PAGE --crop X0,Y0,X1,Y1 --out PNG
                                          find axes and number the tick candidates
  boxgraph validations RECORDS (--only ID,ID | --ids REC/VAL,...) [--json]
                                          judge models against other records' measurements, with the numbers
  boxgraph run RECORD/RUN [--set NAME=VALUE ...] [--batch CSV] [--json]
                                          run one recorded run through the isolated runner and the cache
  boxgraph quantities RECORDS [--json]    what the corpus's quantity registry covers: values per canonical
                                          quantity, unmapped record quantities, missing required conditions
  boxgraph matrix RECORDS --question FILE [--cache DIR] [--json]
                                          run every model whose output is an observation's canonical quantity on
                                          the observations a question names, under their conditions
  boxgraph query SYNTHESIS values --quantity ID | verdicts [--purpose P] [--verdict V] [--min-miss X]
                                          | findings [--kind K] | search WORDS
                                          ask a built synthesis; --json for the rows
  boxgraph relations RECORDS [--only ID,ID]
                                          test the relations entered in some records
  boxgraph figure check RECORD FIG_ID --out PNG
                                          read a recorded figure and draw what was read
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from . import __version__


def _validate(args) -> int:
    from .validate import validate_path

    worst = 0
    for p in args.records:
        cache = args.cache or os.environ.get("BOXGRAPH_CACHE")  # shared by agents and their gates
        rep = validate_path(p, run=not args.no_run, cache_dir=Path(cache) if cache else None)
        print(rep.text())
        if not rep.sound:
            worst = 1
    return worst


def _build(args) -> int:
    import signal

    from . import monitor as M

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    cache = Path(args.cache) if args.cache else out / "cache"  # a shared cache reuses runs made elsewhere
    (out / "records").mkdir(exist_ok=True)
    mon = M.Monitor(budget_minutes=args.budget, log=None if args.quiet else M.stderr_log,
                    interval=args.progress_every, ledger=cache / "ledger.json", workers=args.workers)

    def stop(signum, frame):  # the first signal ends the build early and cleanly; a second one ends it at once
        if mon.stop_reason is not None:
            raise KeyboardInterrupt
        mon.stop("the build was stopped")
        M.stderr_log("stopping: skipping what is not cached and writing what is done (again to quit at once)")

    old = {sig: signal.signal(sig, stop) for sig in (signal.SIGINT, signal.SIGTERM)}

    def write_record(sid, b):  # each record's product exists as soon as the record is built
        (out / "records" / f"{sid}.json").write_text(json.dumps(b.to_json(), indent=1, default=str))

    try:
        with M.use(mon):
            code = _build_products(args, out, cache, mon, write_record)
    finally:
        for sig, h in old.items():
            signal.signal(sig, h)
        mon.finish()
        (out / "timings.json").write_text(json.dumps(mon.timings(), indent=1))
    if args.profile:
        print("slowest units:")
        for r in mon.slowest(args.profile):
            print(f"  {r['seconds']:9.1f} s  {r['kind']:10} {r['unit']}  ({r['uncached']} uncached executions)")
    return code


def _build_products(args, out: Path, cache: Path, mon, write_record) -> int:
    import yaml

    from .explore import render_explorer
    from .overview import build_matrices, render_overview
    from .report import build_index, render_figure_check, render_html, render_markdown, review, trace_check
    from .synthesis import build_synthesis, to_json

    syn = build_synthesis(Path(args.records), cache_dir=cache, save_readings=args.save_readings,
                          workers=args.workers, on_record=write_record)
    syn_plain = to_json(syn)
    for sid, b in syn["builds"].items():
        (out / "records" / f"{sid}.json").write_text(json.dumps(b, indent=1, default=str))
    (out / "synthesis.json").write_text(json.dumps(syn_plain, indent=1, sort_keys=True, default=str))
    from .products import render_review_queue

    (out / "review_queue.md").write_text(render_review_queue(syn_plain["review_queue"]))
    content = yaml.safe_load(Path(args.overview).read_text()) if args.overview else None
    matrices = build_matrices(syn_plain, content) if content else None
    with mon.unit("stage", "report"):
        sents = review(syn)
        problems = trace_check(sents, build_index(syn))
        (out / "review.json").write_text(json.dumps([vars(s) for s in sents], indent=1))
        (out / "report.md").write_text(render_markdown(syn, sents, matrices=matrices))
        (out / "report.html").write_text(render_html(syn, sents, title=args.title, figdir=out / "figures", matrices=matrices))
        (out / "figures.html").write_text(render_figure_check(syn, figdir=out / "figures", title=f"{args.title}: figure readings"))
    # the overlays go beside the page (explorer_files/), so it stays small however large the corpus;
    # --standalone embeds them in one file instead
    images = None if args.standalone else out / "explorer_files"
    with mon.unit("stage", "explorer"):
        (out / "explorer.html").write_text(render_explorer(syn_plain, title=f"{args.title}: explorer", figdir=out / "figures",
                                                           image_dir=images, image_prefix="explorer_files/"))
    with mon.unit("stage", "overview"):
        render_overview(syn_plain, out / "overview", title=args.title, content=content,
                        content_dir=Path(args.overview).parent if args.overview else None)
    for sid, p in syn["papers"].items():
        state = ("sound" if p.get("sound") else "NOT SOUND") + (", incomplete" if p.get("incomplete") else "")
        t = p.get("tally", {})
        print(f"{sid:28} {state:10} reproduction: reproduced {t.get('reproduced', 0)}  close {t.get('close', 0)}  "
              f"not reproduced {t.get('not reproduced', 0)}  no verdict {t.get('no verdict', 0)}")
        for purpose, tp in (p.get("tally_by_purpose") or {}).items():
            if purpose != "reproduction":
                print(f"{'':39}{purpose}: reproduced {tp['reproduced']}  close {tp['close']}  "
                      f"not reproduced {tp['not reproduced']}  no verdict {tp['no verdict']}")
    print(f"findings: {len(syn['findings'])}  relations: {len(syn['relations'])}  families: {len(syn['families'])}  "
          f"cross-paper checks: {sum(1 for x in syn['cross_checks'] if x.get('status') == 'checked')}")
    build = syn["build"]
    if build["partial"]:
        print(f"PARTIAL BUILD ({build['why']}): {len(build['skipped'])} units skipped; they are listed in "
              f"{out / 'synthesis.json'} under build.skipped. Not for publication.")
        for x in build["skipped"][:20]:
            print(f"  skipped {x['kind']} {x['unit']}")
        if len(build["skipped"]) > 20:
            print(f"  ... and {len(build['skipped']) - 20} more")
    if problems:
        print("review tracer problems:", *problems, sep="\n  ")
        return 2
    print(f"wrote {out / 'report.html'}, {out / 'figures.html'}, {out / 'explorer.html'} and {out / 'overview' / 'index.html'}")
    return 0


def _publish(args) -> int:
    """Copy a finished build's overview to a site folder, with the Synthesis it was built from."""
    from .publish import PartialBuild, publish

    try:
        files = publish(Path(args.build), Path(args.site), Path(args.records) if args.records else None)
    except PartialBuild as e:
        print(f"not published: {e}")
        return 1
    print(f"published {len(files)} files to {args.site}: {', '.join(files)}")
    return 0


def _fetch(args) -> int:
    from . import fetch as F

    only = set(args.only.split(",")) if args.only else None
    store = None
    if not args.plan:
        if not args.store:
            print("say where the sources are kept: --from FOLDER_OR_LINK, or $BOXGRAPH_SOURCES")
            return 2
        store = F.open_store(args.store)
    rows = F.fetch(Path(args.records), store, root=Path(args.root) if args.root else None, only=only, urls=args.urls)
    queue = F.reading_queue(Path(args.records), root=Path(args.root) if args.root else None, only=only)
    if args.json:
        print(json.dumps({"sources": rows, "reading_queue": queue}, indent=1))
    else:
        for r in rows:
            if r["status"] != "present":
                print(f"{r['record']:24} {r['status']:10} {r['file']}" + (f"  ({r['detail']})" if r.get("detail") else ""))
        tally = {s: sum(r["status"] == s for r in rows) for s in sorted({r["status"] for r in rows})}
        print("sources: " + (", ".join(f"{n} {s}" for s, n in tally.items()) or "none"))
        for q in queue:
            if q["state"] != "done":
                print(f"reading {q['record']}/{q['id']:20} {q['state']:22} p. {q['page']} {q['where']}: {q['what']}")
    return 1 if any(r["status"] in ("mismatch", "failed") for r in rows) else 0


def _digest(args) -> int:
    from .sources import tree_digest

    print(tree_digest(Path(args.path)))
    return 0


def _quantities(args) -> int:
    """What the corpus's quantity registry covers, read from the records without building them."""
    from .registry import coverage
    from .store import load_all, load_registry, registry_path

    reg = load_registry(args.records)
    if reg is None:
        print(f"no quantity registry: {registry_path(args.records)} does not exist")
        return 1
    cov = coverage({lr.record.source.id: lr for lr in load_all(args.records)}, reg)
    if args.json:
        print(json.dumps(cov, indent=1, sort_keys=True, default=str))
        return 0
    n = cov["mapped"] + cov["declared_none"] + len(cov["unmapped"])
    print(f"{len(reg)} canonical quantities; {cov['mapped']} of {n} record quantities mapped, "
          f"{cov['declared_none']} say they have none, {len(cov['unmapped'])} unmapped")
    for c in cov["canonical"]:
        needs = f" (requires {', '.join(c['requires'])})" if c["requires"] else ""
        print(f"  {c['group']:<16} {c['id']:<32} {len(c['values']):>4} values in "
              f"{len({v['record'] for v in c['values']})} records{needs}")
    for u in cov["unmapped"]:
        print(f"  unmapped: {u['record']}/{u['quantity']} ({u['data']} data)")
    for m in cov["missing_conditions"]:
        print(f"  {m['datum']}: {m['quantity']} requires {', '.join(m['requires'])}")
    for m in cov["mixed_kinds"]:
        kinds = ", ".join(f"{n} {k}" for k, n in m["kinds"].items())
        print(f"  {m['quantity']}: values of different kinds, not to be pooled as they are ({kinds})")
    return 0


def _matrix(args) -> int:
    """Every model that can be matched to a question's observations, run on them and judged."""
    import yaml

    from .matrix import question_matrix, render_matrix

    cache = args.cache or os.environ.get("BOXGRAPH_CACHE")
    m = question_matrix(args.records, yaml.safe_load(Path(args.question).read_text()), cache_dir=Path(cache) if cache else None)
    print(json.dumps(m, indent=1, sort_keys=True, default=str) if args.json else render_matrix(m))
    return 0


def _query(args) -> int:
    """Ask a built synthesis: values of a canonical quantity, verdicts, findings, or a text search."""
    from . import products as PR

    syn = json.loads(Path(args.synthesis).read_text())
    if args.what == "values":
        if not args.quantity:
            print("values needs --quantity ID (see `boxgraph quantities`)")
            return 2
        try:
            rows = PR.query_values(syn, args.quantity)
        except KeyError:
            known = ", ".join(c["id"] for c in (syn.get("quantities") or {}).get("canonical") or []) or "none: the corpus has no registry"
            print(f"no canonical quantity {args.quantity!r} in this synthesis (it holds: {known})")
            return 1
        lines = [f"{r['datum']:<40} {r['printed'] if r['printed'] is not None else '(' + r['kind'] + ')':>12} {r['unit']:<10} "
                 f"p. {r['page']}  {r['origin']}"
                 + (f"  {', '.join(f'{k} {v}' for k, v in r['conditions'].items())}" if r["conditions"] else "") for r in rows]
    elif args.what == "verdicts":
        rows = PR.query_verdicts(syn, args.purpose, args.verdict, args.min_miss)
        lines = [f"{r['id']:<48} {r['purpose'] or '':<14} {r['verdict'] or '-':<15} "
                 + (f"miss {r['relative_miss'] * 100:.3g}%" if r["relative_miss"] is not None else "") for r in rows]
    elif args.what == "findings":
        rows = PR.query_findings(syn, args.kind)
        lines = [f"{r['kind']:<24} {r['subject']:<40} {r['detail']}" for r in rows]
    else:
        if not args.text:
            print("search needs the text to look for")
            return 2
        rows = PR.search(syn, " ".join(args.text))
        lines = [f"{r['kind']:<9} {r['id']:<44} {r['text'][:160]}" for r in rows]
    print(json.dumps(rows, indent=1, sort_keys=True, default=str) if args.json else "\n".join(lines))
    return 0


def _relations(args) -> int:
    from .atlas import test_relation
    from .store import load_all, model_by_id

    records = {lr.record.source.id: lr for lr in load_all(args.records)}
    only = set(args.only.split(",")) if args.only else set(records)
    bad = 0
    for sid in sorted(only & set(records)):
        for rel in records[sid].record.relations:
            missing = []
            for gid in (rel.a, rel.b):
                src, _, mid = gid.partition("/")
                if src not in records or model_by_id(records[src], mid) is None:
                    missing.append(gid)
            if missing:
                bad += 1
                print(f"{sid}/{rel.id:28} ERROR      no model {', '.join(missing)}")
                continue
            cache = os.environ.get("BOXGRAPH_CACHE")  # shared with the agents and the build
            r = test_relation(rel, records, source=sid, cache_dir=Path(cache) if cache else None)
            err = f"  max error {r.error:.3g}" if r.error is not None else ""
            print(f"{sid}/{rel.id:28} {r.status:10} {rel.kind.value} {rel.a} -> {rel.b}{err}  {r.detail}")
    for sid in sorted(only - set(records)):
        bad += 1
        print(f"{sid}: no such record under {args.records}")
    return 1 if bad else 0


def _validations(args) -> int:
    """The models of these records judged against measurements in the others (validations.yaml)."""
    from .synthesis import check_validations, validation_rows

    only = [s for s in (args.only or "").split(",") if s]
    ids = [s for s in (args.ids or "").split(",") if s]
    if not only and not ids:
        print("name records with --only or validations with --ids")
        return 2
    cache = args.cache or os.environ.get("BOXGRAPH_CACHE")
    res = check_validations(args.records, only, cache_dir=Path(cache) if cache else None, ids=ids or None)
    bad = sum(1 for v in res if v["status"] != "checked")
    if args.json:
        print(json.dumps(validation_rows(res), indent=1, default=str))
        return 1 if bad else 0
    for v in res:
        if v["status"] != "checked":
            print(f"{v['id']:44} {v['status']}")
            continue
        verd = str(v.get("verdict") or v.get("purpose") or "")
        tgt = str(v.get("against") or v.get("purpose") or "")
        print(f"{v['id']:44} {verd:15} {v['model']} against {tgt}"
              + (f"  [{_miss_text(v.get('miss'))}]" if v.get("miss") else "")
              + (f"  ({'; '.join(v['correspondences'])})" if v["correspondences"] else ""))
    if not res:
        print("no validations between these records")
    return 1 if bad else 0


def _miss_text(miss: dict) -> str:
    from .report import miss_text

    return miss_text(miss)


def _value(text: str):
    """A value given on the command line or in a batch file: a number where it reads as one, else JSON, else text."""
    try:
        return json.loads(text)
    except ValueError:
        return text


def _run(args) -> int:
    """One recorded run, alone or once per row of a batch file, through the isolated runner and the cache."""
    import csv

    from .engine import Builder, BuildError, RunRequest
    from .store import RecordLoadError, load_record

    target = Path(args.run)
    cache = args.cache or os.environ.get("BOXGRAPH_CACHE")
    try:
        b = Builder(load_record(target.parent), cache_dir=Path(cache) if cache else None)
    except (RecordLoadError, OSError) as e:
        print(f"{target.parent} is not a record ({e}); name the run as RECORD/RUN")
        return 2
    sets = {}
    for item in args.set or []:
        name, eq, value = item.partition("=")
        if not eq:
            print(f"--set takes name=value, got {item!r}")
            return 2
        sets[name.strip()] = _value(value.strip())
    try:
        if args.batch:
            with open(args.batch, newline="") as f:
                rows = [{k.strip(): _value(v.strip()) for k, v in row.items() if v is not None and v.strip() != ""}
                        for row in csv.DictReader(f)]
            res = b.run_rows(target.name, [{**sets, **row} for row in rows])
            for i, (row, r) in enumerate(zip(rows, res)):
                line = {"row": i, "inputs": row, "ok": r["ok"]}
                line.update({k: r[k] for k in ("outputs", "se", "error") if k in r})
                print(json.dumps(line, default=str))
            return 0 if all(r["ok"] for r in res) else 1
        r = b.run_one(target.name, sets)
    except RunRequest as e:
        print(e)
        return 2
    except BuildError as e:
        print(e)
        return 1
    if args.json:
        print(json.dumps(r, indent=1, default=str))
    elif not r["ok"]:
        print(f"{r['run']}: {r['error']}")
    else:
        print(f"{r['run']} (model {r['model']})")
        for sym, v in r["outputs"].items():
            shown = f"{len(v['y'])} values over {v['x'][0]:g} to {v['x'][-1]:g} {v['x_unit'] or ''}: {v['y']}" if isinstance(v, dict) else v
            print(f"  {sym} = {shown} {r['units'][sym]}")
    if not args.json:
        for line in _judged_text(r.get("comparisons") or []):
            print(line)
    return 0 if r["ok"] else 1


def _judged_text(comparisons: list[dict]) -> list[str]:
    """What `boxgraph run` says of the comparisons that judge a run: nothing unless one allows something."""
    lines = []
    for c in comparisons:
        allow = c["allowances"]
        if not allow:
            continue
        parts = []
        if "align_x" in allow:
            parts.append(f"a shift along x of up to {allow['align_x']['max_shift']} ({allow['align_x']['basis']})")
        if "conditions_ok" in allow:
            parts.append(f"differing conditions ({allow['conditions_ok']})")
        lines.append(f"  comparison {c['comparison']} judges {c['output']} against {c['printed']} and allows " + "; ".join(parts))
    if lines:
        lines.append("  not applied here: these are the run's outputs as computed, so their difference from the printed "
                     "values is not the build's miss or verdict for those comparisons")
    return lines


def _ingest(args) -> int:
    from .ingest import ingest

    pages = None
    if args.pages:
        a, b = args.pages.split("-")
        pages = (int(a), int(b))
    d = ingest(Path(args.pdf), args.id, Path(args.records), pages=pages, images=not args.no_images)
    print(f"ingested {args.pdf} into {d}")
    return 0


def _crop(text):
    return tuple(float(v) for v in text.split(",")) if text else None


def _figure_page(args) -> int:
    from PIL import Image, ImageDraw

    from . import digitize as D

    img = D.render(args.pdf, args.page, dpi=args.dpi)
    im = Image.fromarray(img)
    dr = ImageDraw.Draw(im)
    H, W = img.shape[:2]
    for x in range(0, W, 100):
        dr.line([(x, 0), (x, H)], fill=(255, 140, 0) if x % 500 else (220, 40, 40), width=1)
        dr.text((x + 2, 2), str(x), fill=(220, 40, 40))
    for y in range(0, H, 100):
        dr.line([(0, y), (W, y)], fill=(255, 140, 0) if y % 500 else (220, 40, 40), width=1)
        dr.text((2, y + 2), str(y), fill=(220, 40, 40))
    im.save(args.out)
    print(f"page {args.page} at {args.dpi} dpi: {W} x {H} px; ruler every 100 px -> {args.out}")
    return 0


def _figure_axes(args) -> int:
    from . import digitize as D

    img = D.render(args.pdf, args.page, dpi=args.dpi, crop=_crop(args.crop))
    skew = D.find_skew(img)
    img = D.deskew(img)
    if abs(skew) >= 0.1:
        print(f"the figure is tilted by {skew:.2f} degrees; positions below are in the straightened crop")
    try:
        f = D.find_axes(img)
    except D.CalibrationError as e:
        print(f"no axes found: {e}")
        return 1
    D.overlay_candidates(img, f, args.out)
    print(f"crop {args.crop or 'whole page'} at {args.dpi} dpi; plot box (c0, r0, c1, r1) = {[round(b, 1) for b in f.box]}")
    print("x candidates (column in the crop); * = in the evenly spaced tick set:")
    print("  " + "  ".join(f"x{i}={c:.1f}{'*' if c in f.x_ticks else ''}" for i, c in enumerate(f.x_candidates)))
    print("y candidates (row in the crop):")
    print("  " + "  ".join(f"y{i}={c:.1f}{'*' if c in f.y_ticks else ''}" for i, c in enumerate(f.y_candidates)))
    print(f"x ticks: {[round(c, 1) for c in f.x_ticks]}")
    print(f"y ticks: {[round(c, 1) for c in f.y_ticks]}")
    print(f"numbered candidates drawn on {args.out}")
    return 0


def _figure_check(args) -> int:
    from .engine import Builder
    from .store import load_record

    lr = load_record(args.record)
    b = Builder(lr)
    if args.fig not in b.figures:
        print(f"no figure reading {args.fig!r} in {args.record}")
        return 1
    res = b.read_figure(args.fig, overlay_to=args.out)
    if res.get("residual_px"):
        print(f"{res['where']}: {res['what']}; calibration misfit x {res['residual_px'][0]:.2f} px, y {res['residual_px'][1]:.2f} px")
    for r in res["readings"]:
        if r["found"]:
            print(f"  x = {r['x']:g}: y = {r['y']:.4g}  [{r['lo']:.4g}, {r['hi']:.4g}]  {r['note']}")
        else:
            print(f"  x = {r['x']:g}: NOT FOUND  {r['note']}")
    for e in res["errors"]:
        print(f"  ERROR {e}")
    if res.get("overlay"):
        print(f"drawn on {res['overlay']}")
    return 1 if res["errors"] else 0


def _figure_read(args) -> int:
    import yaml

    from . import digitize as D
    from . import figures as FG
    from .schema import FigureReading

    spec = yaml.safe_load(Path(args.spec).read_text())
    pdf = Path(spec.pop("pdf"))
    if not pdf.is_absolute():
        pdf = Path(args.spec).parent / pdf
    fr = FigureReading.model_validate(spec)
    img = D.render(pdf, fr.page, dpi=fr.dpi, crop=tuple(fr.crop))
    reader = None
    if fr.mode == "code" and fr.code:
        from .engine import read_with_code

        code = Path(args.spec).parent / fr.code

        def reader(im, at):
            return read_with_code(code, im, at)
    res = FG.apply(fr, img, overlay_to=args.overlay, code_reader=reader)
    Path(args.out).write_text(json.dumps(res, indent=1))
    for r in res["readings"]:
        print(f"  x = {r['x']:g}: " + (f"y = {r['y']:.4g}  [{r['lo']:.4g}, {r['hi']:.4g}]  {r['note']}" if r["found"]
                                         else f"NOT FOUND  {r['note']}"))
    for e in res["errors"]:
        print(f"  ERROR {e}")
    return 1 if res["errors"] else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="boxgraph", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--version", action="version", version=__version__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("validate", help="check that records are sound")
    v.add_argument("records", nargs="+")
    v.add_argument("--no-run", action="store_true", help="skip running the models")
    v.add_argument("--cache", help="cache directory for model runs (default: $BOXGRAPH_CACHE, if set)")
    v.set_defaults(fn=_validate)
    b = sub.add_parser("build", help="build the Synthesis and the report")
    b.add_argument("records")
    b.add_argument("--out", default="build")
    b.add_argument("--title", default="BoxGraph Synthesis")
    b.add_argument("--standalone", action="store_true", help="embed the explorer's images in the page (one file)")
    b.add_argument("--overview", help="YAML with the overview's introduction, links and case studies")
    b.add_argument("--cache", help="cache directory for model runs (default: OUT/cache)")
    b.add_argument("--save-readings", action="store_true",
                   help="save the numbers read from each figure beside its record (readings.json), for builds without the papers")
    b.add_argument("--workers", type=int, default=1, help="model processes at once: records, their runs and validations are spread over them (default 1)")
    b.add_argument("--budget", type=float, metavar="MINUTES",
                   help="stop making new runs after this long: what is not cached is skipped and the build is marked partial")
    b.add_argument("--profile", type=int, nargs="?", const=20, default=0, metavar="N",
                   help="print the N slowest units at the end (default 20); every unit's time is in OUT/timings.json")
    b.add_argument("--progress-every", type=float, default=30.0, metavar="SECONDS",
                   help="how often the log reports done / planned (default 30)")
    b.add_argument("--quiet", action="store_true", help="no plan and no progress on stderr")
    b.set_defaults(fn=_build)
    pb = sub.add_parser("publish", help="copy a finished build's overview, Synthesis and tables to a site folder")
    pb.add_argument("build", help="the build's output folder (boxgraph build --out)")
    pb.add_argument("site", help="the folder a site serves, e.g. site/<corpus>")
    pb.add_argument("--records", help="the records the build was made from, to name their commit")
    pb.set_defaults(fn=_publish)
    vl = sub.add_parser("validations", help="judge the models of some records against measurements in the others")
    vl.add_argument("records")
    vl.add_argument("--only", help="comma-separated record ids (each record's validations against the others)")
    vl.add_argument("--ids", help="comma-separated validation ids, each '<record>/<validation>' (builds only the records they need)")
    vl.add_argument("--json", action="store_true",
                    help="one object per validation: verdict, computed, printed, differences, the miss, degrees of freedom, envelope")
    vl.add_argument("--cache", help="cache directory for model runs (default: $BOXGRAPH_CACHE, if set)")
    vl.set_defaults(fn=_validations)
    rn = sub.add_parser("run", help="run one recorded run, alone or once per row of a batch file")
    rn.add_argument("run", help="RECORD/RUN: the record's folder and the id of one of its runs")
    rn.add_argument("--set", action="append", metavar="NAME=VALUE",
                    help="set an input (in its model port's unit) or a setting; may be given several times")
    rn.add_argument("--batch", metavar="CSV",
                    help="a file with one column per input or setting and one row per run; prints one JSON line per row")
    rn.add_argument("--json", action="store_true", help="print the inputs, settings and outputs as JSON")
    rn.add_argument("--cache", help="cache directory for model runs (default: $BOXGRAPH_CACHE, if set)")
    rn.set_defaults(fn=_run)
    rl = sub.add_parser("relations", help="test the relations entered in some records")
    rl.add_argument("records")
    rl.add_argument("--only", help="comma-separated record ids whose relations to test (default: all)")
    rl.set_defaults(fn=_relations)
    qn = sub.add_parser("quantities", help="what the corpus's quantity registry covers, and what is unmapped")
    qn.add_argument("records")
    qn.add_argument("--json", action="store_true", help="the whole coverage as JSON, with every value of each canonical quantity")
    qn.set_defaults(fn=_quantities)
    mx = sub.add_parser("matrix", help="run every model that matches a question's observations on them, and judge each")
    mx.add_argument("records")
    mx.add_argument("--question", required=True, help="a YAML file: {id, title, observations: ['<record>/<datum>'], models?}")
    mx.add_argument("--cache", help="the run cache to use (default: $BOXGRAPH_CACHE)")
    mx.add_argument("--json", action="store_true")
    mx.set_defaults(fn=_matrix)

    qy = sub.add_parser("query", help="ask a built synthesis: values of a quantity, verdicts, findings, or a text search")
    qy.add_argument("synthesis", help="a build's synthesis.json")
    qy.add_argument("what", choices=["values", "verdicts", "findings", "search"])
    qy.add_argument("text", nargs="*", help="search: the words to look for in sources, models and questions")
    qy.add_argument("--quantity", help="values: the canonical quantity's id")
    qy.add_argument("--purpose", help="verdicts: reproduction, consistency, validation, prediction or fit")
    qy.add_argument("--verdict", help="verdicts: the verdict word")
    qy.add_argument("--min-miss", type=float, help="verdicts: least miss, as a fraction of the printed value; largest first")
    qy.add_argument("--kind", help="findings: the kind of finding")
    qy.add_argument("--json", action="store_true")
    qy.set_defaults(fn=_query)

    ft = sub.add_parser("fetch", help="copy absent sources into the local corpus folder from a store, checked against "
                        "the digests the records pin; list the figure readings that wait on them")
    ft.add_argument("records")
    ft.add_argument("--from", dest="store", default=os.environ.get("BOXGRAPH_SOURCES"),
                    help="where the sources are kept: a folder, or the link of a folder shared by link "
                         "(default: $BOXGRAPH_SOURCES). Never written into the repository")
    ft.add_argument("--only", help="comma-separated record ids")
    ft.add_argument("--root", help="the project folder source paths are relative to (default: the folder holding the records' parent, else this folder)")
    ft.add_argument("--urls", action="store_true", help="also try the `url` of a code or data record that pins a digest")
    ft.add_argument("--plan", action="store_true", help="say what is absent and what waits on it; fetch nothing")
    ft.add_argument("--json", action="store_true")
    ft.set_defaults(fn=_fetch)
    dg = sub.add_parser("digest", help="print the sha256 digest that pins a code folder or data file")
    dg.add_argument("path")
    dg.set_defaults(fn=_digest)
    i = sub.add_parser("ingest", help="extract page text and images from a PDF")
    i.add_argument("pdf")
    i.add_argument("--id", required=True)
    i.add_argument("--records", default="records")
    i.add_argument("--pages", help="first-last PDF pages that belong to the source")
    i.add_argument("--no-images", action="store_true")
    i.set_defaults(fn=_ingest)
    f = sub.add_parser("figure", help="read figures: choose a crop, find axes, check a reading")
    fsub = f.add_subparsers(dest="figcmd", required=True)
    fp = fsub.add_parser("page", help="render a page with a pixel ruler")
    fp.add_argument("pdf")
    fp.add_argument("page", type=int)
    fp.add_argument("--dpi", type=int, default=300)
    fp.add_argument("--out", required=True)
    fp.set_defaults(fn=_figure_page)
    fa = fsub.add_parser("axes", help="find axes and number tick candidates in a crop")
    fa.add_argument("pdf")
    fa.add_argument("page", type=int)
    fa.add_argument("--dpi", type=int, default=300)
    fa.add_argument("--crop", help="x0,y0,x1,y1 in pixels at --dpi")
    fa.add_argument("--out", required=True)
    fa.set_defaults(fn=_figure_axes)
    fc = fsub.add_parser("check", help="read a recorded figure and draw the reading")
    fc.add_argument("record")
    fc.add_argument("fig")
    fc.add_argument("--out", required=True)
    fc.set_defaults(fn=_figure_check)
    fr_ = fsub.add_parser("read", help="read a figure from a standalone spec (a figure reading plus `pdf:`)")
    fr_.add_argument("spec")
    fr_.add_argument("--out", required=True, help="JSON file for the readings")
    fr_.add_argument("--overlay", help="PNG to draw the reading on")
    fr_.set_defaults(fn=_figure_read)
    args = ap.parse_args(argv)
    return args.fn(args)
