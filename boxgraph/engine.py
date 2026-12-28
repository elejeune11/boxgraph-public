"""The build of one record: runs, comparisons, refinement, alternatives.

Everything here is a deterministic function of the authored record
(principles 5 and 11). Model code runs in a separate interpreter with a
timeout. Results are cached by the hash of (code, inputs, settings).
"""

from __future__ import annotations

import hashlib
import json
import math
import subprocess
import sys
import threading
import time
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any

import yaml

from . import monitor as M
from . import precision as P
from . import units as U
from .schema import ROLE_OUTPUT_ORIGIN, Added, ComparisonPurpose, Datum, ModelRole, Origin
from .store import LoadedRecord, RecordLoadError, load_registry, model_by_id

RUNNER = Path(__file__).with_name("_runner.py")
RUN_TIMEOUT = 2 * 3600  # a model run that takes longer is stopped: long simulations are normal, a hang is not
READ_TIMEOUT = 15 * 60  # figure-reading code
DEFAULT_TIMEOUT = RUN_TIMEOUT



ERROR_BARS = {"sem": "SEM", "sd": "SD", "ci95": "95% CI", "range": "range", "unstated": "unstated error"}

WRITTEN = ("article", "preprint", "thesis", "book")  # sources whose models a reader translates from text


class BuildError(RuntimeError):
    pass


class RunRequest(ValueError):
    """A run was asked for from outside in a way the record does not allow."""


class _Deferred(Exception):
    """Raised in place of a model call while a batch gathers its calls."""


BATCH_REL = 1e-9  # run_batch must give what run gives to this relative difference


def _same_number(a, b) -> bool:
    if isinstance(a, dict) and isinstance(b, dict):
        return set(a) == set(b) and all(_same_number(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(_same_number(x, y) for x, y in zip(a, b))
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool) and not isinstance(b, bool):
        return math.isclose(a, b, rel_tol=BATCH_REL, abs_tol=1e-300)
    return a == b


class Skipped(BuildError):
    """The build did not run this: its budget was spent, or it was stopped. Not a problem of the record."""


# --------------------------------------------------------------------------
# Values: what a node holds once the record is loaded or a run has produced it
# --------------------------------------------------------------------------


@dataclass
class Value:
    id: str
    quantity: str
    unit: str
    scale: str
    origin: str
    kind: str  # 'printed' | 'added' | 'output'
    value: float | None = None  # scalar
    printed: P.Printed | None = None
    index: list[float] | None = None  # table / curve
    index_quantity: str | None = None
    index_unit: str | None = None
    values: list[float | None] | None = None
    printed_values: list[P.Printed | None] | None = None
    spread: list[float | None] | None = None  # optional paired spread/SD curve at the same index
    printed_spread: list[P.Printed | None] | None = None
    spread_kind: str | None = None
    conditions: dict[str, str] = field(default_factory=dict)
    run: str | None = None  # for outputs: which run made it
    se: float | None = None  # sampling error of a scalar from repeated runs of a model with randomness
    ses: list[float | None] | None = None  # the same, value by value, for a curve
    # computed through a scaling law printed without its prefactor (that model's id); chained: through others too
    prefactor_model: str | None = None
    prefactor_chained: bool = False
    reader_model: str | None = None  # computed through a model the reader built, not the paper (its id)
    label: str | None = None  # a label, for a value from a closed set of labels (DECISIONS, Categorical results)
    categories: list[str] | None = None  # that set; set for every label value, printed or computed

    @property
    def is_category(self) -> bool:
        return self.categories is not None

    @property
    def is_table(self) -> bool:
        return self.values is not None

    def to_json(self) -> dict:
        d = {
            "id": self.id,
            "quantity": self.quantity,
            "unit": self.unit,
            "scale": self.scale,
            "origin": self.origin,
            "kind": self.kind,
        }
        if self.is_table:
            d["index"] = self.index
            d["index_unit"] = self.index_unit
            d["values"] = self.values
            if self.spread is not None:
                d["spread"] = self.spread
            if self.spread_kind is not None:
                d["spread_kind"] = self.spread_kind
        else:
            d["value"] = self.value
            if self.spread_kind is not None:
                d["spread_kind"] = self.spread_kind
        if self.printed is not None:
            d["printed"] = self.printed.text
        if self.run:
            d["run"] = self.run
        if self.se:
            d["se"] = self.se
        if self.ses:
            d["ses"] = self.ses
        if self.conditions:
            d["conditions"] = self.conditions
        if self.prefactor_model:
            d["prefactor_model"] = self.prefactor_model
            d["prefactor_chained"] = self.prefactor_chained
        if self.reader_model:
            d["reader_model"] = self.reader_model
        if self.is_category:
            d["label"] = self.label
            d["categories"] = self.categories
        return d


def _safe_parse(text: str) -> P.Printed | None:
    try:
        return P.parse(text)
    except P.PrintedError:
        return None


def value_from_datum(d: Datum) -> Value:
    if d.category is not None:
        return Value(id=d.id, quantity=d.quantity, unit=d.unit, scale=d.scale, origin=d.origin.value, kind="printed",
                     label=d.category, categories=list(d.categories), conditions=dict(d.conditions))
    if d.table is not None:
        idx = [_safe_parse(x) for x in d.table.index]
        vals = [_safe_parse(x) for x in d.table.values]
        spr_p = [_safe_parse(x) for x in d.table.spread] if d.table.spread is not None else None
        return Value(
            id=d.id, quantity=d.quantity, unit=d.unit, scale=d.scale, origin=d.origin.value, kind="printed",
            index=[p.value if p else None for p in idx], index_quantity=d.table.index_quantity,
            index_unit=d.table.index_unit, values=[p.value if p else None for p in vals], printed_values=vals,
            spread=[p.value if p else None for p in spr_p] if spr_p is not None else None,
            printed_spread=spr_p, spread_kind=d.table.spread_kind,
            conditions=dict(d.conditions),
        )
    p = _safe_parse(d.printed)
    kind = None
    if p is not None and d.spread is not None:  # the spread it is printed with is what it is judged against
        p, kind = _with_spread(p, d.spread), d.spread.kind
    return Value(id=d.id, quantity=d.quantity, unit=d.unit, scale=d.scale, origin=d.origin.value, kind="printed",
                 value=p.value if p else None, printed=p, spread_kind=kind, conditions=dict(d.conditions))


def _with_spread(p: P.Printed, s) -> P.Printed:
    """A printed value with the spread its datum gives: one sd or sem either side, or the printed range or
    interval. The text stays as printed; a spread that cannot be read leaves the value as it was."""
    try:
        if s.kind in ("sd", "sem"):
            w = abs(P.parse(getattr(s, s.kind)).value)
            return P.Printed(text=p.text, value=p.value, lo=p.value - w, hi=p.value + w, how="uncertainty")
        lo, hi = (P.parse(x).value for x in getattr(s, s.kind))
        return P.Printed(text=p.text, value=p.value, lo=min(lo, hi), hi=max(lo, hi), how="range")
    except P.PrintedError:
        return p


def value_from_added(a: Added, override: str | None = None) -> Value:
    text = override if override is not None else a.printed
    p = _safe_parse(text)
    return Value(id=a.id, quantity=a.quantity, unit=a.unit, scale=a.scale, origin=Origin.assumed.value, kind="added",
                 value=p.value if p else None, printed=p, conditions=dict(a.conditions))


# --------------------------------------------------------------------------
# Executing model code
# --------------------------------------------------------------------------


_CACHE: dict[str, Any] = {}


def shared_dir(path: Path) -> Path | None:
    """The shared code of the corpus a piece of record code belongs to: the folder `shared/` beside the
    corpus's records folder (corpora/<name>/shared/), if there is one (DECISIONS, Shared code of a corpus)."""
    p = Path(path).resolve()
    for d in (p, *p.parents):
        if (d / "source.yaml").is_file():
            s = d.parent.parent / "shared"
            return s if s.is_dir() else None
    return None


def _imports(code: bytes) -> set[str] | None:
    """The full names of the modules a piece of code imports, read from its text and not run; None when they
    cannot be read off it (it does not parse, or it imports by a name it computes)."""
    import ast

    try:
        tree = ast.parse(code)
    except (SyntaxError, ValueError):
        return None
    out: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            out |= {a.name for a in node.names}
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""
            out |= {base} | {f"{base}.{a.name}".strip(".") for a in node.names}
        elif (isinstance(node, ast.Name) and node.id in ("__import__", "exec", "eval", "import_module", "run_path")) or (
                isinstance(node, ast.Attribute) and node.attr in ("import_module", "__import__", "run_path", "run_module")):
            return None
    return out


def shared_bytes(path: Path, code: list[bytes] | None = None) -> bytes:
    """The shared code of a corpus: all of it, for a record's digest; for a cache key, the modules that `code`
    (the code the result comes from) imports, and those they import in turn. A package counts
    whole, and all shared code counts where the imports of some code cannot be read."""
    s = shared_dir(path)
    if s is None:
        return b""
    files = sorted(f for f in s.rglob("*.py") if "__pycache__" not in f.parts)
    if code is not None:
        top = {f: f.relative_to(s).parts[0].removesuffix(".py") for f in files}
        reached: set[str] = set()
        todo = list(code)
        while todo:
            names = _imports(todo.pop())
            found = set(top.values()) if names is None else {part for n in names for part in n.split(".")} & set(top.values())
            for f in files:
                if top[f] in found - reached:
                    todo.append(f.read_bytes())
            reached |= found
        files = [f for f in files if top[f] in reached]
    return b"".join(b"\0shared:" + str(f.relative_to(s)).encode() + b"\0" + f.read_bytes() for f in files)


def _code_bytes(path: Path, figure: bool = False) -> bytes:
    """Everything a piece of record code can load, for its cache key: the file itself, the shared
    helpers beside it (files whose names start with '_'), any other code in a model's own folder, and,
    through the models it is declared to be built from (model.yaml `built_from`), their code too; and the
    corpus's shared modules that any of this code imports.
    Figure code may import any module beside it, so all code in its folder counts."""
    out: list[bytes] = []
    texts: list[bytes] = []
    seen: set[Path] = set()
    visited: set[Path] = set()  # model folders, so a cycle in built_from ends

    def add(p: Path) -> None:
        p = p.resolve()
        if p in seen or not p.is_file():
            return
        seen.add(p)
        texts.append(p.read_bytes())
        out.append(p.name.encode() + b"\0" + texts[-1])

    def add_model_dir(d: Path) -> None:
        if d.resolve() in visited:
            return
        visited.add(d.resolve())
        for f in sorted(d.glob("*.py")):
            add(f)
        spec = d / "model.yaml"
        if spec.is_file():
            try:
                built = (yaml.safe_load(spec.read_text()) or {}).get("built_from") or []
            except yaml.YAMLError:
                built = []
            for mid in sorted(built):
                add_model_dir(d.parent / str(mid))

    path = Path(path)
    add(path)
    if (path.parent / "model.yaml").is_file():
        add_model_dir(path.parent)
    else:
        for f in sorted(path.parent.glob("*.py" if figure else "_*.py")):
            add(f)
    return b"\0\0".join(out) + shared_bytes(path, texts)


def _shared_arg(path: Path) -> str | None:
    s = shared_dir(path)
    return str(s) if s is not None else None


def _cache_key(code: bytes, calls: list[dict]) -> str:
    h = hashlib.sha256(code)
    h.update(json.dumps(calls, sort_keys=True, default=str).encode())
    return h.hexdigest()


def _cache_read(cf: Path):
    """A cached result, or None when there is none or the file is cut short."""
    try:
        return json.loads(cf.read_text())
    except (OSError, ValueError):
        return None


def _cache_write(cf: Path, res) -> None:
    """Write whole or not at all: concurrent builds share the cache."""
    import os
    import tempfile

    cf.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=cf.parent, prefix=cf.name + ".tmp")
    with os.fdopen(fd, "w") as f:
        f.write(json.dumps(res))
    os.replace(tmp, cf)


_SANDBOX: bool | None = None


def sandbox_available() -> bool:
    """Whether record code can be run without network access here: a Linux user and network
    namespace (`unshare -rn`). Checked once."""
    global _SANDBOX
    if _SANDBOX is None:
        import shutil

        try:
            _SANDBOX = bool(shutil.which("unshare")) and subprocess.run(
                ["unshare", "-rn", "true"], capture_output=True, timeout=10).returncode == 0
        except (OSError, subprocess.SubprocessError):
            _SANDBOX = False
    return _SANDBOX


def _runner_argv() -> list[str]:
    """The isolated runner: a fresh interpreter ignoring the environment and user site, and, where the
    system allows it, with no network (record code is written by agents and may come from papers)."""
    base = [sys.executable, "-I", str(RUNNER)]
    return ["unshare", "-rn", *base] if sandbox_available() else base


# One thread each for the numerical libraries of record code: the same arithmetic on every machine,
# and several workers do not fight over the cores (DECISIONS, An observable build).
_ONE_THREAD = {k: "1" for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS",
                                "VECLIB_MAXIMUM_THREADS")}


def _isolated(req: dict, timeout: float, cwd: str, what: str, count: bool = True) -> dict:
    """One request to the isolated runner, within `timeout` and within what the build has left.
    Raises Skipped when the build's time ran out first, BuildError for anything else that fails.
    It waits for one of the build's slots first: no more runner processes than workers are alive at once."""
    import os

    mon = M.active()
    if count:
        mon.miss()
    with mon.slots:
        left = mon.remaining()
        if left is not None and left <= 0:
            raise Skipped(mon.why_skipped())
        proc = subprocess.Popen(_runner_argv(), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                text=True, cwd=cwd, env={**os.environ, **_ONE_THREAD})
        t0, data = time.monotonic(), json.dumps(req)
        while True:
            try:
                out, err = proc.communicate(data, timeout=1.0)
                break
            except subprocess.TimeoutExpired:
                data = None  # already sent; communicate() may be called again
                over = time.monotonic() - t0 >= timeout
                left = mon.remaining()
                if over or (left is not None and left <= 0):
                    proc.kill()
                    proc.communicate()
                    if over:
                        raise BuildError(f"{what}: timed out after {timeout}s") from None
                    raise Skipped(mon.why_skipped()) from None
    if proc.returncode != 0 or not out.strip():
        raise BuildError(f"{what}: runner failed: {err[-2000:]}")
    try:
        return json.loads(out)
    except json.JSONDecodeError:
        raise BuildError(f"the runner's reply could not be read: {out[:300]!r}") from None


def _run_calls(req: dict, calls: list[dict], timeout: float, model_path: Path) -> list[dict]:
    """A model's calls through the runner: in one process, or, when the build has several workers, in
    as many as it has, each taking a stretch of the calls. The calls are independent (a model's code
    keeps nothing between them), so the results are the same list either way; so is the cache key."""
    mon = M.active()
    n = min(mon.workers, len(calls)) if req["want"] == "run" else 1
    size = -(-len(calls) // n) if n else 1
    parts = [calls[i:i + size] for i in range(0, len(calls), size)] or [calls]
    mon.miss()

    def one(part):
        return _isolated({**req, "calls": part}, timeout, str(model_path.parent), str(model_path), count=False)

    results = []
    for out in M.spread(one, parts):  # in order: the first failing stretch is the error reported
        if not out.get("ok"):
            raise BuildError(f"{model_path}: {out.get('error')}\n{out.get('trace', '')}")
        results += out["results"]
    return results


def execute(model_path: Path, calls: list[dict], timeout: int = DEFAULT_TIMEOUT, cache_dir: Path | None = None,
            source: Path | None = None, source_version: str | None = None) -> list[dict]:
    """Run a model's code on each call, in the isolated runner. `source` is the folder of the source's
    own code (a software record), given to the code as $BOXGRAPH_SOURCE; its version is part of the key."""
    key = _cache_key(_code_bytes(model_path) + (f"\0source:{source_version}".encode() if source else b""), calls)
    if key in _CACHE:
        if cache_dir is not None and not (cache_dir / f"{key}.json").exists():
            _cache_write(cache_dir / f"{key}.json", _CACHE[key])  # so the next process finds it too
        return _CACHE[key]
    if cache_dir is not None:
        res = _cache_read(cache_dir / f"{key}.json")
        if res is not None:
            _CACHE[key] = res
            return res
    req = {"model_path": str(model_path.resolve()), "calls": calls, "want": "run",
           "source": str(Path(source).resolve()) if source else None, "shared": _shared_arg(model_path)}
    res = _run_calls(req, calls, timeout, model_path)
    _CACHE[key] = res
    if cache_dir is not None:
        _cache_write(cache_dir / f"{key}.json", res)
    return res


def has_run_batch(model_path: Path) -> bool:
    """Whether a model's code defines run_batch at its top level (read, not imported)."""
    import ast

    try:
        tree = ast.parse(Path(model_path).read_text())
    except (OSError, SyntaxError):
        return False
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == "run_batch":
            return True
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "run_batch" for t in node.targets):
            return True
        if isinstance(node, (ast.Import, ast.ImportFrom)) and any((a.asname or a.name) == "run_batch" for a in node.names):
            return True
    return False


def execute_many(model_path: Path, rows: list[list[dict]], timeout: int = DEFAULT_TIMEOUT, cache_dir: Path | None = None,
                 source: Path | None = None, source_version: str | None = None) -> list[list[dict]]:
    """Each row's calls, as execute() would run them, with every row the cache does not hold sent to the
    runner in one request. A model that defines run_batch is called through it, once per stretch of
    calls with the same settings, and its rows are cached apart from single runs: the two paths may
    differ in the last digits, and a build must not depend on whether a batch came first
    (DECISIONS, Running a model from the command line)."""
    batch = has_run_batch(model_path)
    code = _code_bytes(model_path) + (f"\0source:{source_version}".encode() if source else b"") + (b"\0batch" if batch else b"")
    keys = [_cache_key(code, calls) for calls in rows]
    out: list[list[dict] | None] = []
    for key in keys:
        res = _CACHE.get(key)
        if res is None and cache_dir is not None:
            res = _cache_read(cache_dir / f"{key}.json")
        out.append(res)
    todo = [i for i, res in enumerate(out) if res is None]
    if todo:
        flat = [c for i in todo for c in rows[i]]
        req = {"model_path": str(model_path.resolve()), "calls": flat, "want": "batch" if batch else "run",
               "source": str(Path(source).resolve()) if source else None, "shared": _shared_arg(model_path)}
        results, at = _run_calls(req, flat, timeout, model_path), 0
        for i in todo:
            out[i] = results[at:at + len(rows[i])]
            at += len(rows[i])
            _CACHE[keys[i]] = out[i]
            if cache_dir is not None:
                _cache_write(cache_dir / f"{keys[i]}.json", out[i])
    return out


def read_with_code(code_path: Path, image, at: list[float], timeout: int = READ_TIMEOUT,
                   cache_dir: Path | None = None) -> list[dict]:
    """Run a record's figure-reading code, read(image, at), in the isolated runner."""
    import tempfile

    import numpy as np

    img_sha = hashlib.sha256(np.ascontiguousarray(image).tobytes() + str(image.shape).encode()).hexdigest()
    key = _cache_key(_code_bytes(code_path, figure=True), [{"image": img_sha, "at": at, "want": "figure"}])
    if cache_dir is not None:
        cached = _cache_read(cache_dir / f"{key}.json")
        if cached is not None:
            return cached
    with tempfile.TemporaryDirectory() as td:
        np.save(Path(td) / "image.npy", image)
        req = {"model_path": str(code_path.resolve()), "want": "figure", "image": str(Path(td) / "image.npy"), "at": at,
               "shared": _shared_arg(code_path)}
        out = _isolated(req, timeout, str(code_path.parent), code_path.name)
    if not out.get("ok"):
        raise BuildError(f"{code_path.name}: {out.get('error')}")
    res = out["readings"]
    if cache_dir is not None:
        _cache_write(cache_dir / f"{key}.json", res)
    return res


def symbolic(model_path: Path, timeout: int = 120, cache_dir: Path | None = None) -> dict[str, str] | None:
    key = _cache_key(_code_bytes(model_path), [{"want": "symbolic"}])
    if cache_dir is not None:
        cached = _cache_read(cache_dir / f"{key}.json")
        if cached is not None:
            return cached["symbolic"]
    req = {"model_path": str(model_path.resolve()), "want": "symbolic", "shared": _shared_arg(model_path)}
    try:
        out = _isolated(req, timeout, str(model_path.parent), str(model_path))
    except BuildError:
        return None  # a failure is not cached: it may be passing
    if not out.get("ok"):
        return None  # a failure is not cached: it may be fixed
    res = out.get("symbolic")
    if cache_dir is not None:
        _cache_write(cache_dir / f"{key}.json", {"symbolic": res})
    return res


# --------------------------------------------------------------------------
# One record's build
# --------------------------------------------------------------------------


@dataclass
class RunResult:
    id: str
    model: str
    ok: bool
    error: str | None = None
    inputs: dict[str, Any] = field(default_factory=dict)  # symbol -> value used (port unit)
    settings: dict[str, Any] = field(default_factory=dict)
    outputs: dict[str, str] = field(default_factory=dict)  # symbol -> value id
    added_inputs: list[str] = field(default_factory=list)
    replicates: int = 1
    notes: list[str] = field(default_factory=list)


@dataclass
class ComparisonResult:
    id: str
    purpose: str
    computed: str
    printed: str
    ok: bool
    error: str | None = None
    computed_value: Any = None  # in printed unit/scale
    printed_text: Any = None
    difference: Any = None  # computed - printed, in printed unit/scale
    verdict: str | None = None
    per_value: list[str] | None = None
    conditions_note: str | None = None
    computed_se: Any = None  # sampling error of the computed side, in printed unit and scale
    input_rounding: dict | None = None  # the range the printed inputs' rounding allows, when it was tried
    prefactor_model: str | None = None  # the scaling law without a prefactor the computed side rests on
    implied_prefactor: float | None = None  # printed over computed: the one measurement's, or the fitted one
    prefactor_note: str | None = None
    reader_model: str | None = None  # the model the reader built that the computed side rests on
    dof: dict[str, int] | None = None  # graph-derived input origin and target counts
    alignment: dict | None = None  # explicit bounded x-axis alignment summary when align_x is declared
    spread_per_value: list[str] | None = None  # paired spread-curve verdicts when both sides carry spread
    fit: dict | None = None  # a fit's residuals, and how many measured values state an uncertainty (DECISIONS)
    category: dict | None = None  # for labels: the printed and the computed label, and their set
    miss: dict | None = None  # how far computed is from printed, whatever the verdict (DECISIONS, The size of the miss)
    fitted_to: list | None = None  # the printed data the computed side is fitted to, and how (DECISIONS, Fitting lineage)
    purpose_declared: str | None = None  # the purpose as written, when the lineage makes the comparison a fit
    verdict_note: str | None = None  # why the verdict word is what it is, where a rule other than printed digits set it
    reported_only: dict | None = None  # not judged: the data it would need are not in the corpus (DECISIONS, Reported only)
    one_sided: list | None = None  # required conditions of its quantity that only one side names (DECISIONS, Quantity registry)


@dataclass
class RecordBuild:
    source: str
    digest: str
    values: dict[str, Value] = field(default_factory=dict)
    runs: dict[str, RunResult] = field(default_factory=dict)
    comparisons: dict[str, ComparisonResult] = field(default_factory=dict)
    refinements: dict[str, dict] = field(default_factory=dict)
    alternatives: list[dict] = field(default_factory=list)
    figures: dict[str, dict] = field(default_factory=dict)
    problems: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    incomplete: list[str] = field(default_factory=list)  # what the build skipped: its budget was spent, or it was stopped

    def to_json(self) -> dict:
        return {
            "source": self.source,
            "digest": self.digest,
            "values": {k: v.to_json() for k, v in sorted(self.values.items())},
            "runs": {k: vars(v) for k, v in sorted(self.runs.items())},
            "comparisons": {k: vars(v) for k, v in sorted(self.comparisons.items())},
            "refinements": dict(sorted(self.refinements.items())),
            "alternatives": self.alternatives,
            "figures": dict(sorted(self.figures.items())),
            "problems": self.problems,
            "warnings": self.warnings,
            "incomplete": self.incomplete,
        }


def conditions_agree(a: dict[str, str], b: dict[str, str]) -> tuple[bool, list[str]]:
    """Agree when every condition both name has the same value. Returns
    (agree, notes). Values are compared as printed after whitespace
    normalisation, and numerically with units when both parse."""
    notes = []
    agree = True
    for k in sorted(set(a) | set(b)):
        if k not in a or k not in b:
            notes.append(f"condition {k!r} named by one side only")
            continue
        if _cond_equal(a[k], b[k]):
            continue
        agree = False
        notes.append(f"condition {k!r} differs: {a[k]!r} vs {b[k]!r}")
    return agree, notes


def _cond_equal(x: str, y: str) -> bool:
    if " ".join(str(x).split()).lower() == " ".join(str(y).split()).lower():
        return True
    try:
        qx, qy = U.ureg.Quantity(str(x)), U.ureg.Quantity(str(y))
        if qx.dimensionality != qy.dimensionality:
            return False
        return math.isclose(qx.to_base_units().magnitude, qy.to_base_units().magnitude, rel_tol=1e-9)
    except Exception:  # noqa: BLE001
        return False


DEFAULT_REPLICATES = 5
ROUNDING_TRY_WITHIN = 0.10  # a miss larger than this fraction of the printed value is judged as computed
ROUNDING_MAX_INPUTS = 8  # at most this many printed inputs are varied, the most coarsely printed first


def rounding_inputs(inputs: dict[str, str], vals: dict[str, Value]) -> list[str]:
    """The printed inputs whose rounding is carried into a run's result: scalars printed with a
    precision (never added inputs or other runs' outputs), the most coarsely printed first."""
    out = []
    for vid in sorted(set(inputs.values())):
        v = vals.get(vid)
        p = v.printed if v is not None else None
        if v is None or v.kind != "printed" or v.is_table or v.value is None or p is None or not p.has_precision:
            continue
        if p.lo is None or p.hi is None or p.hi <= p.lo:
            continue
        out.append(((p.hi - p.lo) / max(abs(p.value), 1e-300), vid))
    return [vid for _, vid in sorted(out, key=lambda t: (-t[0], t[1]))][:ROUNDING_MAX_INPUTS]


def _mean_se(xs: list) -> tuple[float | None, float | None]:
    """Mean and standard error of repeated runs; a single run has no standard error."""
    xs = [float(x) for x in xs if x is not None and not (isinstance(x, float) and math.isnan(x))]
    if not xs:
        return None, None
    m = sum(xs) / len(xs)
    if len(xs) < 2:
        return m, None
    var = sum((x - m) ** 2 for x in xs) / (len(xs) - 1)
    return m, math.sqrt(var / len(xs))


def _convert_se(y, se, cv: Value, pv: Value) -> float | None:
    """A standard error carried into the printed unit and scale (linearised)."""
    if y is None or not se:
        return None
    a = U.convert(y, cv.unit, pv.unit, cv.scale, pv.scale)
    b = U.convert(y + se, cv.unit, pv.unit, cv.scale, pv.scale)
    return abs(b - a)


def parse_tolerance(text: str) -> tuple[bool, float]:
    """A refinement tolerance: '1%' (relative) or a plain number (absolute, in the output's unit)."""
    tol = str(text).strip()
    try:
        return (True, float(tol[:-1]) / 100) if tol.endswith("%") else (False, float(tol))
    except ValueError:
        raise ValueError(f"tolerance {text!r} is neither a percentage such as '1%' nor a plain number "
                         "in the output's unit") from None


def _index_mismatch(cv: Value, pv: Value) -> str | None:
    """Why two curves cannot be compared point by point, or None: they must be indexed by the same
    quantity at the same x values (after unit conversion), in the same order."""
    if not pv.index or not cv.index:
        return None if not pv.index and not cv.index else "one curve has x values and the other has none"
    if cv.index_quantity != pv.index_quantity:
        return f"the curves are indexed by different quantities: {cv.index_quantity!r} vs {pv.index_quantity!r}"
    xs = [None if x is None else U.convert(x, cv.index_unit, pv.index_unit) for x in cv.index]
    for a, b in zip(xs, pv.index):
        if a is None or b is None:
            continue
        if abs(a - b) > 1e-9 * max(abs(a), abs(b), 1e-300):
            return (f"the curves are at different x values: computed at {cv.index} {cv.index_unit}, "
                    f"printed at {pv.index} {pv.index_unit}")
    return None


# ---- saved figure readings (DECISIONS, Saved figure readings) ---------------
READINGS_FILE = "readings.json"
_READING_KEYS = ("x", "found", "y", "lo", "hi", "bar_lo", "bar_hi", "bar_lo_outer", "bar_hi_outer")


def reading_recipe(lr: LoadedRecord, fr) -> str:
    """A fingerprint of how a figure is read: its reading as recorded, and its code if it has any."""
    how = fr.model_dump(mode="json")
    if how.get("second_of") is None:
        del how["second_of"]  # a reading made before second readings existed keeps its fingerprint
    h = hashlib.sha256(json.dumps(how, sort_keys=True).encode())
    if fr.mode == "code" and fr.code and (lr.path / fr.code).exists():
        h.update((lr.path / fr.code).read_bytes())
    return h.hexdigest()[:16]


def load_saved_readings(lr: LoadedRecord) -> dict:
    f = lr.path / READINGS_FILE
    if not f.exists():
        return {}
    try:
        return json.loads(f.read_text())
    except (OSError, ValueError):
        return {}


def save_readings(lr: LoadedRecord, figures: dict[str, dict]) -> bool:
    """Write the numbers read from each figure beside the record. Only figures read from the page
    are saved; a figure taken from the saved file, or not read, keeps what was saved. Returns
    whether the file changed."""
    saved = load_saved_readings(lr)
    out = {}
    for fr in sorted(lr.record.figures, key=lambda f: f.id):
        res = figures.get(fr.id)
        if res is not None and not res.get("from_saved") and not res.get("errors") and res.get("readings"):
            out[fr.id] = {"recipe": reading_recipe(lr, fr), "where": fr.where, "page": fr.page,
                          "readings": [{k: r[k] for k in _READING_KEYS if k in r} for r in res["readings"]]}
        elif fr.id in saved:
            out[fr.id] = saved[fr.id]
    f = lr.path / READINGS_FILE
    text = json.dumps(out, indent=1, sort_keys=True) + "\n"
    if not out:
        if f.exists():
            f.unlink()
            return True
        return False
    if f.exists() and f.read_text() == text:
        return False
    f.write_text(text)
    return True


def read_and_save(lr: LoadedRecord, cache_dir: Path | None = None) -> bool:
    """Read every figure of one record from its page and save the numbers beside it, as a build with
    save_readings does, running none of its models: for a job that has just made a reading, so that
    the reading does not wait for a whole build to be saved. Returns whether the file changed."""
    return save_readings(lr, Builder(lr, cache_dir=cache_dir).read_figures())


def _differences(read: list[dict], saved: list[dict], rel: float = 1e-6) -> list[str]:
    """Where a reading of the page differs from the saved one."""
    out = []
    if [r.get("x") for r in read] != [r.get("x") for r in saved]:
        return ["the positions read differ"]
    for a, b in zip(read, saved):
        for k in _READING_KEYS[1:]:
            va, vb = a.get(k), b.get(k)
            if isinstance(va, (int, float)) and isinstance(vb, (int, float)) and not isinstance(va, bool):
                if abs(va - vb) > rel * max(abs(va), abs(vb), 1e-12):
                    out.append(f"at x = {a['x']:g}: {k} read {va:.6g}, saved {vb:.6g}")
            elif va != vb:
                out.append(f"at x = {a['x']:g}: {k} read {va!r}, saved {vb!r}")
    return out


def miss_of(r: ComparisonResult, pv: Value | None) -> dict | None:
    """The size of a comparison's miss, in the printed value's unit and scale: for one number its signed
    difference and that difference relative to the printed value; for a curve the RMS, the largest and
    the mean difference, the RMS as a share of the printed range, and the largest relative difference.
    On a logarithmic scale a difference is already a ratio: no relative one is given, and the factor it
    stands for (computed over printed) is reported instead."""
    if not r.ok or pv is None or r.category is not None or r.difference is None:
        return None
    linear = pv.scale == "linear"

    def rel(d, p):
        return d / abs(p) if linear and d is not None and isinstance(p, (int, float)) and p != 0 else None

    def ratio(d):  # on a logarithmic scale: computed over printed, the factor the difference stands for
        if linear or d is None:
            return None
        try:
            return 10.0 ** d if pv.scale == "log10" else math.exp(d)
        except OverflowError:
            return math.inf

    if not isinstance(r.difference, list):
        out = {"n": 1, "difference": r.difference, "relative": rel(r.difference, pv.value)}
        return out if linear else {**out, "ratio": ratio(r.difference)}
    printed = pv.values if pv.values is not None and len(pv.values) == len(r.difference) else [None] * len(r.difference)
    ds = [d for d in r.difference if d is not None]
    if not ds:
        return None
    meas = [p for d, p in zip(r.difference, printed) if d is not None and isinstance(p, (int, float))]
    rels = [abs(x) for x in (rel(d, p) for d, p in zip(r.difference, printed)) if x is not None]
    rms = math.sqrt(sum(d * d for d in ds) / len(ds))
    span = max(meas) - min(meas) if len(meas) > 1 else 0.0
    out = {"n": len(ds), "rms": rms, "max_abs": max(abs(d) for d in ds), "mean": sum(ds) / len(ds),
           "rms_of_range": rms / span if span > 0 else None, "max_relative": max(rels) if rels else None}
    return out if linear else {**out, "max_ratio": ratio(out["max_abs"])}


class Builder:
    def __init__(self, lr: LoadedRecord, cache_dir: Path | None = None, timeout: int = DEFAULT_TIMEOUT,
                 *, lineage=None):
        self.lr = lr
        self._lineage = lineage  # the corpus's fitting lineage; this record's alone when none is given
        try:
            self.registry = load_registry(lr.path)  # the corpus's canonical quantities, if it has any
        except RecordLoadError:
            self.registry = None
        self.canon = {q.id: q.canonical for q in lr.record.quantities if q.canonical}
        self.canon_extra: dict[str, str] = {}  # the same for a record whose values a validation is judged against
        self.rec = lr.record
        self.cache_dir = cache_dir
        self.timeout = timeout
        self.figures = {f.id: f for f in self.rec.figures}
        self.figure_results: dict[str, dict] = {}
        self.saved_readings = load_saved_readings(lr)
        self._img_cache: dict[str, Any] = {}  # bounded per-Builder cache of decoded page crops (max 2)
        self._img_lock = threading.Lock()  # the figures of one record are read on several threads
        self._figure_locks: dict[str, threading.Lock] = {f.id: threading.Lock() for f in self.rec.figures}
        self._rounding_runs: dict[tuple, Any] = {}  # (run, input, end) -> output values, within one build
        self._rounding_half: dict[str, tuple] = {}  # comparison -> (half-widths in computed units, inputs varied)
        self._skipped_values: set[str] = set()  # outputs of runs the build skipped (budget spent, or stopped)
        self._skips = 0  # how many times a run was skipped, to tell what was computed without one
        self._execute = execute  # replaced while a batch gathers its calls (run_rows)

    # -- values -----------------------------------------------------------
    def _base_values(self, overrides: dict[str, str] | None = None) -> dict[str, Value]:
        vals: dict[str, Value] = {}
        for d in self.rec.data:
            vals[d.id] = self._figure_value(d) if d.figure else value_from_datum(d)
        for a in self.rec.added:
            vals[a.id] = value_from_added(a, (overrides or {}).get(a.id))
        return vals

    # -- figures -----------------------------------------------------------
    def _page_image(self, fr):
        from . import digitize as D

        pdf = self.lr.source_file()
        if pdf is None:
            raise BuildError(f"figure {fr.id}: the source file {self.rec.source.file!r} was not found")
        key = hashlib.sha256(f"{pdf.stat().st_size}:{pdf.stat().st_mtime_ns}:{pdf}:{fr.page}:{fr.dpi}:{tuple(fr.crop)}"
                             .encode()).hexdigest()[:24]
        with self._img_lock:
            if key in self._img_cache:
                return self._img_cache[key]
        img = None
        if self.cache_dir is not None:
            f = self.cache_dir / "pages" / f"{key}.png"
            if f.exists():
                try:
                    img = D.load_image(f)
                except Exception:  # cut short by a concurrent writer: render again
                    img = None
        if img is None:
            with M.active().slots:  # the renderer is a process: it counts among the build's workers
                img = D.render(pdf, fr.page, dpi=fr.dpi, crop=tuple(fr.crop))
            if self.cache_dir is not None:
                import os
                import tempfile

                from PIL import Image

                (self.cache_dir / "pages").mkdir(parents=True, exist_ok=True)
                fd, tmp = tempfile.mkstemp(dir=self.cache_dir / "pages", prefix=f"{key}.tmp", suffix=".png")
                os.close(fd)
                Image.fromarray(img).save(tmp)
                os.replace(tmp, self.cache_dir / "pages" / f"{key}.png")
        with self._img_lock:
            if len(self._img_cache) >= 2 and key not in self._img_cache:
                self._img_cache.pop(next(iter(self._img_cache)))
            self._img_cache[key] = img
        return img

    def read_figure(self, fid: str, overlay_to=None) -> dict:
        """Read a figure from its page. A figure is read by one thread at a time, and no more figures are
        in hand at once than the build has workers (DECISIONS, An observable build)."""
        with self._figure_locks[fid]:
            if fid in self.figure_results and overlay_to is None:
                return self.figure_results[fid]
            with M.active().figure_slots:
                return self._read_figure(fid, overlay_to)

    def read_figures(self, unit: str | None = None) -> dict[str, dict]:
        """Every figure of the record, read on as many threads as the build has workers and gathered in
        sorted order: a reading is a function of its page and its recipe alone, so the result does not
        depend on how many read. With `unit`, each reading is timed as a unit of the build under that name."""
        def one(fid: str) -> dict:
            if unit is None:
                return self.read_figure(fid)
            with M.active().unit("figure", f"{unit}/{fid}"):
                return self.read_figure(fid)

        fids = sorted(self.figures)
        return dict(zip(fids, M.spread(one, fids)))

    def _read_figure(self, fid: str, overlay_to=None) -> dict:
        """Read a figure from its page, applying its recorded calibration. Without the page, the
        numbers saved by an earlier build are used if they were read by the same recipe."""
        if fid in self.figure_results and overlay_to is None:
            return self.figure_results[fid]
        from . import figures as FG

        fr = self.figures[fid]
        saved = self.saved_readings.get(fid)
        recipe = reading_recipe(self.lr, fr)
        fresh = saved is not None and saved.get("recipe") == recipe
        state = "none" if saved is None else ("matches" if fresh else "stale")
        pdf = self.lr.source_file()
        differs = self.lr.source_differs() if pdf is not None else None
        if pdf is None or differs:
            res = {"id": fid, "where": fr.where, "what": fr.what, "page": fr.page, "readings": [], "errors": [],
                   "notes": [], "saved": state, "from_saved": False}
            if fresh:
                res.update(readings=[dict(r) for r in saved["readings"]], from_saved=True)
                res["notes"].append("read from the saved reading: " + (
                    f"the source file present is not the one that was read ({differs})" if differs
                    else "the source file is not available"))
            else:
                why = ("there is no saved reading" if saved is None
                       else "its saved reading was made by another recipe (save it again with the source file)")
                gone = (f"the source file present is not the one that was read ({differs})" if differs
                        else "the source file is not available")
                res["notes"].append(f"left out: {gone} and {why}")
                res["unavailable"] = True
            self.figure_results[fid] = res
            return res
        out = overlay_to
        if out is None and self.cache_dir is not None:
            out = self.cache_dir.parent / "figures" / self.rec.source.id / f"{fid}.png"
        reuse_overlay = False
        if overlay_to is None and out is not None and fresh and out.exists():
            try:
                out_st = out.stat()
                src_mtime = pdf.stat().st_mtime_ns
                if fr.mode == "code" and fr.code and (self.lr.path / fr.code).exists():
                    src_mtime = max(src_mtime, (self.lr.path / fr.code).stat().st_mtime_ns)
                reuse_overlay = out_st.st_size > 100 and out_st.st_mtime_ns >= src_mtime
            except OSError:
                reuse_overlay = False
        reader = None
        if fr.mode == "code" and fr.code:
            def reader(img, at, _p=self.lr.path / fr.code):
                return read_with_code(_p, img, at, cache_dir=self.cache_dir)
        try:
            img = self._page_image(fr)
            res = FG.apply(fr, img, overlay_to=None if reuse_overlay else out, code_reader=reader)
        except (BuildError, subprocess.CalledProcessError, OSError) as e:
            img = None
            res = {"id": fid, "where": fr.where, "what": fr.what, "page": fr.page, "readings": [], "errors": [str(e)],
                   "notes": []}
        res["from_saved"] = False
        res["saved"] = state
        diffs = []
        if fresh and not res["errors"]:
            diffs = _differences(res["readings"], saved["readings"])
            if diffs:
                res["saved"] = "differs"
                res["notes"].append("differs from the saved reading: " + "; ".join(diffs[:5])
                                    + (f" (and {len(diffs) - 5} more)" if len(diffs) > 5 else ""))
        if reuse_overlay and out is not None:
            if diffs and img is not None:
                res = FG.apply(fr, img, overlay_to=out, code_reader=reader)
                res["from_saved"] = False
                res["saved"] = "differs"
            elif not res["errors"]:
                res["overlay"] = str(out)
        self.figure_results[fid] = res
        return res

    def second_reading(self, fid: str) -> dict | None:
        """The same figure read a second time, compared point by point (DECISIONS, Second readings):
        per matched point the two values, how far apart they are, and whether that is more than the
        two readings' own bands allow. Values are in the first reading's y unit."""
        others = sorted(f.id for f in self.figures.values() if f.second_of == fid)
        if not others or fid not in self.figures:
            return None
        fr, fr2 = self.figures[fid], self.figures[others[0]]
        first, second = self.read_figure(fid), self.read_figure(others[0])

        def usable(res):
            return [r for r in res["readings"] if r.get("found") and r.get("y") is not None]

        def in_first(q):
            return U.convert(q, fr2.y.unit, fr.y.unit, "linear", "linear")

        a, b = usable(first), usable(second)
        xs = [r["x"] for r in a]
        slack = 0.02 * (max(xs) - min(xs)) if len(xs) > 1 else 0.0  # markers found twice do not land on one x exactly
        left, points = list(b), []
        for r in a:
            near = min(left, key=lambda s: (abs(s["x"] - r["x"]), s["x"]), default=None)
            if near is None or abs(near["x"] - r["x"]) > slack:
                continue
            left.remove(near)
            try:
                y2 = in_first(near["y"])
                lo2, hi2 = sorted(in_first(near.get(k, near["y"])) for k in ("lo", "hi"))
            except (U.UnitError, TypeError, ValueError):
                continue
            lo1, hi1 = sorted((r.get("lo", r["y"]), r.get("hi", r["y"])))
            gap = float(f"{abs(r['y'] - y2):.6g}")
            points.append({"x": r["x"], "y": r["y"], "y_second": y2, "disagreement": gap,
                           "beyond": max(lo1, lo2) > min(hi1, hi2) + 1e-12 * max(abs(hi1), abs(hi2), 1.0)})
        return {"figure": others[0], "points": points, "disagreement": [p["disagreement"] for p in points],
                "max": max((p["disagreement"] for p in points), default=None),
                "beyond_bands": [p["x"] for p in points if p["beyond"]],
                "unmatched": len(a) - len(points)}

    def _figure_value(self, d: Datum) -> Value:
        v = Value(id=d.id, quantity=d.quantity, unit=d.unit, scale=d.scale, origin=d.origin.value, kind="printed",
                  index=[], values=[], printed_values=[], conditions=dict(d.conditions))
        fr = self.figures.get(d.figure)
        if fr is None:
            return v
        res = self.read_figure(fr.id)
        v.index_quantity, v.index_unit = fr.x.quantity, fr.x.unit
        twice = self.second_reading(fr.id)
        second, typical = {}, 0.0
        for p in (twice["points"] if twice else []):  # each pair's difference, in the datum's unit and scale
            try:
                a, b2 = (U.convert(q, fr.y.unit, d.unit, "linear", d.scale) for q in (p["y"], p["y_second"]))
                second[p["x"]] = abs(b2 - a)
            except (U.UnitError, TypeError, ValueError):
                continue
        if second:  # the figure's typical difference: one pair that happens to coincide measures nothing
            typical = math.sqrt(sum(g * g for g in second.values()) / len(second))
        for r in res["readings"]:
            v.index.append(r["x"])
            if not r["found"]:
                v.values.append(None)
                v.printed_values.append(None)
                continue
            bars = r.get("bar_lo") is not None
            # a measured value with error bars: the bar, widened by how precisely its ends were read,
            # is its printed interval; otherwise the reading's own precision is
            lo_k, hi_k = ("bar_lo_outer", "bar_hi_outer") if bars else ("lo", "hi")
            if bars and (r.get(lo_k) is None or r.get(hi_k) is None):
                lo_k, hi_k = "bar_lo", "bar_hi"  # a reading that gives only the bar's ends
            try:
                y, lo, hi = (U.convert(q, fr.y.unit, d.unit, "linear", d.scale) for q in (r["y"], r[lo_k], r[hi_k]))
            except (U.UnitError, TypeError, ValueError, KeyError):  # a reading without usable numbers has no value
                v.values.append(None)
                v.printed_values.append(None)
                continue
            lo, hi = min(lo, hi), max(lo, hi)
            v.values.append(y)
            what = f" ({ERROR_BARS.get(fr.error_bars, 'unstated kind of')} bar)" if bars else ""
            if fr.mode == "code":
                what += " read by the record's code"
            if r["x"] in second and not bars and typical > 0:
                # read twice: the band is what the two readings measured, not what one reader estimated
                half = max(typical, second[r["x"]])
                lo, hi = y - half, y + half
                what += f"; band measured from two readings (the other: {twice['figure']})"
            v.printed_values.append(P.Printed(f"{y:.4g} [{lo:.4g}, {hi:.4g}]{what} read from {fr.where}", y, lo, hi,
                                              "figure_bar" if bars else "figure"))
        return v

    def _run_levels(self) -> list[list]:
        """The runs in topological levels: each level's runs take inputs only from the levels before it."""
        produced = {}
        models_map = {m.id: m for m in self.rec.models}
        pipes_map = {p.id: p for p in self.rec.pipelines}
        for r in self.rec.runs:
            m = models_map.get(r.model) if r.model else None
            p = pipes_map.get(r.pipeline) if r.pipeline else None
            syms = list(m.outputs) if m else (list(p.outputs) if p else list(r.outputs))
            for sym in syms:
                produced[r.outputs.get(sym, f"{r.id}.{sym}")] = r.id
                produced[f"{r.id}.{sym}"] = r.id
        deps = {r.id: {produced[i] for i in (*r.inputs.values(), *r.sweep.values()) if i in produced}
                for r in self.rec.runs}
        levels, done = [], set()
        runs = {r.id: r for r in self.rec.runs}
        while len(done) < len(runs):
            ready = sorted(rid for rid in runs if rid not in done and deps[rid] <= done)
            if not ready:
                raise BuildError(f"{self.rec.source.id}: runs form a cycle: {sorted(set(runs) - done)}")
            levels.append([runs[rid] for rid in ready])
            done.update(ready)
        return levels

    def _run_order(self) -> list:
        """Topological order of runs: a run whose input is another run's output goes after it."""
        return [r for level in self._run_levels() for r in level]

    def _port_curve(self, v: Value, port, symbol: str, run_id: str) -> dict:
        """A whole curve for a curve port: its points with both x and y, in the port's units."""
        if v.quantity != port.quantity:
            raise BuildError(f"run {run_id}: input {symbol} expects quantity {port.quantity!r}, got {v.id} measuring {v.quantity!r}")
        if not v.is_table:
            raise BuildError(f"run {run_id}: input {symbol} takes a curve; {v.id} is a single value")
        if v.index_quantity != port.curve.quantity:
            raise BuildError(f"run {run_id}: input {symbol} takes a curve indexed by {port.curve.quantity!r}; "
                             f"{v.id} is indexed by {v.index_quantity!r}")
        pts = [(x, y) for x, y in zip(v.index, v.values) if x is not None and y is not None]
        if not pts:
            raise BuildError(f"run {run_id}: input {symbol} ({v.id}) has no readable point")
        return {"x": [U.convert(x, v.index_unit, port.curve.unit) for x, _ in pts],
                "y": [U.convert(y, v.unit, port.unit, v.scale, port.scale) for _, y in pts]}

    def _port_value(self, v: Value, port, symbol: str, run_id: str) -> float:
        if v.is_table:
            raise BuildError(f"run {run_id}: input {symbol} takes one number; {v.id} is a curve "
                             "(sweep over its x values, or give the model a curve port)")
        if v.quantity != port.quantity:
            raise BuildError(f"run {run_id}: input {symbol} expects quantity {port.quantity!r}, got {v.id} measuring {v.quantity!r}")
        if v.value is None:
            raise BuildError(f"run {run_id}: input {symbol} ({v.id}) has no readable value")
        return U.convert(v.value, v.unit, port.unit, v.scale, port.scale)

    # -- one run asked for from outside (DECISIONS, Running a model from the command line) --------
    def _upstream_values(self, run) -> dict[str, Value]:
        """The record's values and the outputs of the runs this run takes its inputs from."""
        order = self._run_order()
        produced = {}
        for r in order:
            for sym in self._output_symbols(r):
                produced[r.outputs.get(sym, f"{r.id}.{sym}")] = r
                produced[f"{r.id}.{sym}"] = r
        need: set[str] = set()

        def walk(r) -> None:
            for vid in (*r.inputs.values(), *r.sweep.values()):
                up = produced.get(vid)
                if up is not None and up.id not in need:
                    need.add(up.id)
                    walk(up)

        walk(run)
        vals = self._base_values()
        for r in order:
            if r.id in need:
                rr, new = self._do_run(r, vals)
                if not rr.ok:
                    raise BuildError(f"run {r.id}, which {run.id} takes an input from, failed: {rr.error}")
                vals.update(new)
        return vals

    def _split_overrides(self, run, row: dict) -> tuple[dict, dict]:
        """A row of name = value as overrides of the run's inputs and of its model's settings."""
        model = model_by_id(self.lr, run.model) if run.model else None
        if model is None:
            if row:
                raise RunRequest(f"run {run.id} runs a pipeline: its inputs and settings cannot be set from outside")
            return {}, {}
        settings = {**model.settings, **run.settings}
        ins, sets = {}, {}
        for name, value in row.items():
            if name in run.sweep:
                raise RunRequest(f"{name} is swept by run {run.id}; it cannot be set to one value")
            if name in model.inputs:
                if model.inputs[name].curve:
                    raise RunRequest(f"{name} is a curve port of model {model.id}; it cannot be set to one value")
                ins[name] = float(value)
            elif name in settings:
                sets[name] = value
            else:
                raise RunRequest(f"{name!r} is neither an input nor a setting of run {run.id}: its inputs are "
                                 f"{sorted(model.inputs)}, its settings {sorted(settings)}")
        return ins, sets

    def _shown(self, run, rr: RunResult, new: dict[str, Value]) -> dict:
        """A run's result as plain data: each output in its port's unit, a swept or curve output as x and y."""
        out = {"run": f"{self.rec.source.id}/{run.id}", "model": rr.model, "ok": rr.ok}
        if not rr.ok:
            return {**out, "error": rr.error}
        outputs, units, ses = {}, {}, {}
        for sym, oid in sorted(rr.outputs.items()):
            v = new[oid]
            units[sym] = v.unit
            if v.is_category:
                outputs[sym] = v.label
            elif v.is_table:
                outputs[sym] = {"x": v.index, "y": v.values, "x_unit": v.index_unit}
                if v.ses:
                    ses[sym] = v.ses
            else:
                outputs[sym] = v.value
                if v.se is not None:
                    ses[sym] = v.se
        out.update({"inputs": rr.inputs, "settings": rr.settings, "outputs": outputs, "units": units})
        if ses:
            out["se"] = ses
        if rr.notes:
            out["notes"] = rr.notes
        return out

    def run_rows(self, run_id: str, rows: list[dict], batch: bool = True) -> list[dict]:
        """A recorded run once per row of overrides (inputs in their port's unit, settings by name), through
        the isolated runner and the cache. With `batch`, the rows the cache does not hold go to the runner
        together, and to the model's run_batch where it defines one."""
        run = next((r for r in self.rec.runs if r.id == run_id), None)
        if run is None:
            raise RunRequest(f"{self.rec.source.id} has no run {run_id!r}; its runs are {sorted(r.id for r in self.rec.runs)}")
        split = [self._split_overrides(run, row) for row in rows]
        vals = self._upstream_values(run)
        if run.pipeline or not batch:
            return [self._shown(run, *self._do_run_now(run, vals, sets or None, **({"input_override": ins} if not run.pipeline else {})))
                    for ins, sets in split]
        gathered: list[tuple | None] = []

        def gather(path, calls, **kw):
            gathered.append((path, calls, kw))
            raise _Deferred

        early: dict[int, tuple] = {}
        self._execute = gather
        try:
            for i, (ins, sets) in enumerate(split):
                n = len(gathered)
                try:
                    early[i] = self._do_run_now(run, vals, sets or None, ins)  # ended before its model was called
                except _Deferred:
                    pass
                if len(gathered) == n:
                    gathered.append(None)
            todo = [x for x in gathered if x is not None]
            results = iter(execute_many(todo[0][0], [calls for _, calls, _ in todo], timeout=self.timeout, cache_dir=self.cache_dir,
                                        source=todo[0][2].get("source"), source_version=todo[0][2].get("source_version"))
                           if todo else [])
            out = []
            for i, (ins, sets) in enumerate(split):
                if gathered[i] is None:
                    out.append(self._shown(run, *early[i]))
                    continue
                flat = next(results)
                self._execute = lambda *a, _flat=flat, **kw: _flat
                out.append(self._shown(run, *self._do_run_now(run, vals, sets or None, ins)))
            return out
        finally:
            self._execute = execute

    def run_one(self, run_id: str, overrides: dict | None = None) -> dict:
        """One recorded run, with some of its inputs or settings set from outside, and the comparisons
        that judge its outputs: a run alone applies none of what they allow."""
        return {**self.run_rows(run_id, [dict(overrides or {})], batch=False)[0], "comparisons": self.judged_by(run_id)}

    def judged_by(self, run_id: str) -> list[dict]:
        """The record's comparisons whose computed value is an output of this run, each with what it
        allows that the run itself does not apply (DECISIONS, Running a model from the command line)."""
        run = next((r for r in self.rec.runs if r.id == run_id), None)
        symbol = {oid: sym for sym, oid in sorted((run.outputs if run else {}).items(), reverse=True)}
        out = []
        for c in sorted(self.rec.comparisons, key=lambda c: c.id):
            if c.computed not in symbol:
                continue
            allow: dict = {}
            if c.align_x is not None:
                allow["align_x"] = {"max_shift": c.align_x.max_shift, "basis": c.align_x.basis}
            if c.conditions_ok:
                allow["conditions_ok"] = c.conditions_ok
            out.append({"comparison": c.id, "purpose": c.purpose.value, "output": symbol[c.computed],
                        "printed": c.printed, "allowances": allow})
        return out

    def check_batch(self, run) -> str | None:
        """Whether a model's run_batch gives what its run gives on this recorded run; what differs, if not."""
        path = self.lr.model_code.get(run.model) if run.model else None
        if path is None or not has_run_batch(path):
            return None
        gathered = []

        def gather(path, calls, **kw):
            gathered.append((calls, kw))
            raise _Deferred

        try:
            vals = self._upstream_values(run)
        except BuildError:
            return None  # the build has already reported the run it rests on
        self._execute = gather
        try:
            self._do_run_now(run, vals)
        except _Deferred:
            pass
        finally:
            self._execute = execute
        if not gathered:
            return None
        calls, kw = gathered[0]
        try:
            one = execute(path, calls, **kw)
            many = execute_many(path, [calls], **kw)[0]
        except BuildError as e:
            return f"run_batch could not be checked against run: {e}"
        for k, (a, b) in enumerate(zip(one, many)):
            for sym in sorted(set(a) | set(b)):
                if not _same_number(a.get(sym), b.get(sym)):
                    return (f"run_batch and run disagree on output {sym} (call {k + 1} of {len(one)}): "
                            f"run gives {a.get(sym)!r}, run_batch {b.get(sym)!r}")
        return None

    def _do_run(self, run, vals: dict[str, Value], settings_override: dict | None = None) -> tuple[RunResult, dict[str, Value]]:
        """One run, timed as a unit of the build. A run the build skipped, or one that needs the output
        of a skipped run, is skipped: its outputs are remembered so that what rests on them is too."""
        name = f"{self.rec.source.id}/{run.id}"
        waits = sorted(vid for vid in [*run.inputs.values(), *run.sweep.values()] if vid in self._skipped_values)
        if waits:
            res = RunResult(id=run.id, model=run.model or run.pipeline or "", ok=False,
                            error=f"{M.SKIPPED}needs {', '.join(waits)}, which the build skipped")
        else:
            with M.active().unit("run", name):
                res, new = self._do_run_now(run, vals, settings_override)
        if M.is_skip(res.error):
            res.error = M.reason(res.error)
            self._skips += 1
            M.active().skip("run", name, res.error)
            ports = self._output_symbols(run)
            self._skipped_values.update(run.outputs.get(sym, f"{run.id}.{sym}") for sym in ports)
            return res, {}
        return res, new

    def _output_symbols(self, run) -> list[str]:
        if run.pipeline:
            pipe = next((p for p in self.rec.pipelines if p.id == run.pipeline), None)
            return sorted(pipe.outputs) if pipe is not None else sorted(run.outputs)
        model = model_by_id(self.lr, run.model) if run.model else None
        return sorted(model.outputs) if model is not None else sorted(run.outputs)

    def _do_run_now(self, run, vals: dict[str, Value], settings_override: dict | None = None,
                    input_override: dict[str, float] | None = None) -> tuple[RunResult, dict[str, Value]]:
        if run.pipeline:
            from .pipelines import PipelineError, execute_pipeline

            pipe = next((p for p in self.rec.pipelines if p.id == run.pipeline), None)
            res = RunResult(id=run.id, model=run.pipeline, ok=False)
            if pipe is None:
                res.error = f"unknown pipeline {run.pipeline}"
                return res, {}
            p_ins: dict[str, Value] = {}
            for sym, vid in run.inputs.items():
                if vid not in vals:
                    res.error = f"run {run.id}: input {sym} refers to unknown {vid}"
                    return res, {}
                p_ins[sym] = vals[vid]
            p_sw: dict[str, Value] = {}
            for sym, vid in run.sweep.items():
                if vid not in vals:
                    res.error = f"run {run.id}: sweep {sym} refers to unknown {vid}"
                    return res, {}
                p_sw[sym] = vals[vid]
            sid = self.rec.source.id
            try:
                pres = execute_pipeline(
                    sid, self.lr, pipe, {sid: self.lr}, {sid}, {sid: (vals, {}, {})},
                    pipeline_inputs=p_ins, pipeline_sweep=p_sw,
                    settings_override={**run.settings, **(settings_override or {})},
                    cache_dir=self.cache_dir,
                )
            except PipelineError as e:
                res.error = str(e)
                return res, {}
            new: dict[str, Value] = {}
            for sym, vobj in pres["outputs"].items():
                oid = run.outputs.get(sym, f"{run.id}.{sym}")
                res.outputs[sym] = oid
                new[oid] = replace(vobj, id=oid, run=run.id)
            res.added_inputs = list(pres["added_inputs"])
            res.ok = True
            return res, new
        model = model_by_id(self.lr, run.model) if run.model else None
        res = RunResult(id=run.id, model=run.model or "", ok=False)
        if model is None:
            res.error = f"unknown model {run.model}"
            return res, {}
        if not model.runnable:
            res.error = f"model {model.id} is not runnable: {model.not_runnable_reason}"
            return res, {}
        path = self.lr.model_code.get(model.id)
        if path is None:
            res.error = f"model {model.id} has no model.py"
            return res, {}
        missing = set(model.inputs) - set(run.inputs) - set(run.sweep)
        extra = (set(run.inputs) | set(run.sweep)) - set(model.inputs)
        if missing or extra:
            res.error = f"inputs do not match model {model.id}: missing {sorted(missing)}, unknown {sorted(extra)}"
            return res, {}
        settings = dict(model.settings)
        settings.update(run.settings)
        if settings_override:
            settings.update(settings_override)
        res.settings = settings
        try:
            base_inputs = {}
            for sym, vid in run.inputs.items():
                if vid not in vals:
                    raise BuildError(f"run {run.id}: input {sym} refers to unknown {vid}")
                v = vals[vid]
                if v.kind == "added":
                    res.added_inputs.append(vid)
                port = model.inputs[sym]
                base_inputs[sym] = (self._port_curve(v, port, sym, run.id) if port.curve
                                    else self._port_value(v, port, sym, run.id))
            base_inputs.update(input_override or {})  # a value asked for from outside, in the port's unit
            res.inputs = {sym: ({"curve_of": run.inputs[sym], **x} if isinstance(x, dict) else x)
                          for sym, x in base_inputs.items()}
            sweep_index = None
            if run.sweep:
                if len(run.sweep) != 1:
                    raise BuildError(f"run {run.id}: only one sweep input is supported")
                (ssym, sid), = run.sweep.items()
                tv = vals.get(sid)
                if tv is None or not tv.is_table:
                    raise BuildError(f"run {run.id}: sweep {ssym} needs a table datum, got {sid}")
                port = model.inputs[ssym]
                if tv.index_quantity != port.quantity:
                    raise BuildError(f"run {run.id}: sweep {ssym} expects {port.quantity!r}, table {sid} is indexed by {tv.index_quantity!r}")
                sweep_index = [U.convert(x, tv.index_unit, port.unit, "linear", port.scale) for x in tv.index]
                points = [{**base_inputs, ssym: x} for x in sweep_index]
                res.inputs[ssym] = {"sweep_of": sid, "values": sweep_index}
            else:
                points = [base_inputs]
            n_rep = run.replicates or (DEFAULT_REPLICATES if model.stochastic else 1)
            if n_rep > 1 and "seed" not in settings:
                raise BuildError(f"run {run.id}: repeating model {model.id} needs a `seed` setting")
            res.replicates = n_rep
            seeds = [settings["seed"] + k for k in range(n_rep)] if n_rep > 1 else [None]
            calls = [{"inputs": pt, "settings": settings if s is None else {**settings, "seed": s}}
                     for pt in points for s in seeds]
            source = self.lr.source_file() if model.software else None
            flat = self._execute(path, calls, timeout=self.timeout, cache_dir=self.cache_dir, source=source,
                                 source_version=self.rec.source.version)
            results = [flat[i * n_rep:(i + 1) * n_rep] for i in range(len(points))]  # per point, per seed
        except (BuildError, U.UnitError) as e:
            res.error = str(e)
            return res, {}
        origin = Origin.run.value if model.software else ROLE_OUTPUT_ORIGIN[model.role].value
        seen_cond: dict[str, set[str]] = {}
        for vid in run.inputs.values():
            for k, c in vals[vid].conditions.items():
                seen_cond.setdefault(k, set()).add(str(c))
        # inputs that disagree on a condition give a mixed one, which no single value agrees with
        cond = {k: " | ".join(sorted(cs)) for k, cs in sorted(seen_cond.items())}
        res.notes += [f"inputs disagree on {k}: {cond[k]}" for k in cond if len(seen_cond[k]) > 1]
        marks = self._marks(model, [vals[vid] for vid in run.inputs.values()])
        new: dict[str, Value] = {}
        for sym, port in model.outputs.items():
            oid = run.outputs.get(sym, f"{run.id}.{sym}")
            res.outputs[sym] = oid
            if port.categories is not None:  # a label computed by the model's code, or None when it declines
                got = [r.get(sym) for reps in results for r in reps]
                if sweep_index is not None or len(got) != 1:
                    res.error = f"output {sym} is a label: it cannot be swept or repeated over seeds"
                    return res, {}
                if got[0] is not None and got[0] not in port.categories:
                    res.error = f"output {sym} gave {got[0]!r}, which is not one of its categories {port.categories}"
                    return res, {}
                new[oid] = Value(id=oid, quantity=port.quantity, unit=port.unit, scale=port.scale, origin=origin,
                                 kind="output", label=got[0], categories=list(port.categories), conditions=cond,
                                 run=run.id, **marks)
                continue
            if port.curve:
                got = [r.get(sym) for reps in results for r in reps]
                if sweep_index is not None or len(got) != 1:
                    res.error = f"output {sym} is a curve: it cannot be swept or repeated over seeds"
                    return res, {}
                c = got[0]
                if not (isinstance(c, dict) and isinstance(c.get("x"), list) and isinstance(c.get("y"), list)
                        and len(c["x"]) == len(c["y"])):
                    res.error = f"output {sym} is a curve port: the model must return {{'x': [...], 'y': [...]}} of one length"
                    return res, {}
                spr_out = None
                if "spread" in c and c["spread"] is not None:
                    if not isinstance(c["spread"], list) or len(c["spread"]) != len(c["x"]):
                        res.error = f"output {sym} spread must be a list of the same length as x and y"
                        return res, {}
                    spr_out = [None if s is None else float(s) for s in c["spread"]]
                new[oid] = Value(id=oid, quantity=port.quantity, unit=port.unit, scale=port.scale, origin=origin,
                                 kind="output", index=[float(x) for x in c["x"]], index_quantity=port.curve.quantity,
                                 index_unit=port.curve.unit, values=[None if y is None else float(y) for y in c["y"]],
                                 spread=spr_out, conditions=cond, run=run.id, **marks)
                continue
            if any(isinstance(r.get(sym), list) for reps in results for r in reps):
                res.error = f"output {sym} is a list; use a sweep to produce a curve"
                return res, {}
            stats = [_mean_se([r.get(sym) for r in reps]) for reps in results]
            if sweep_index is not None:
                tv = vals[run.sweep[next(iter(run.sweep))]]
                new[oid] = Value(id=oid, quantity=port.quantity, unit=port.unit, scale=port.scale, origin=origin,
                                 kind="output", index=list(tv.index), index_quantity=tv.index_quantity,
                                 index_unit=tv.index_unit, values=[m for m, _ in stats], conditions=cond, run=run.id,
                                 ses=[s for _, s in stats] if n_rep > 1 else None, **marks)
            else:
                m, s = stats[0]
                new[oid] = Value(id=oid, quantity=port.quantity, unit=port.unit, scale=port.scale, origin=origin,
                                 kind="output", value=m, conditions=cond, run=run.id, se=s if n_rep > 1 else None,
                                 **marks)
        res.ok = True
        return res, new

    def _marks(self, model, inputs: list[Value]) -> dict:
        """What a run's outputs carry from its model and its inputs (DECISIONS, Scaling laws and reconstructed
        models): the scaling law without a prefactor they rest on, and the reader's model they rest on."""
        up = next((v.prefactor_model for v in inputs if v.prefactor_model), None)
        if model.prefactor == "unknown":
            pf, chained = model.id, up is not None
        else:
            pf, chained = up, up is not None
        # an uncited model is the reader's in a written source; in released code or data it is the reader's
        # processing of the source's own files, and in this_work every model is the author's own
        own = bool(model.reconstructed) or (model.stated.none is not None and self.rec.source.kind.value in WRITTEN)
        reader = model.id if own else next((v.reader_model for v in inputs if v.reader_model), None)
        return {"prefactor_model": pf, "prefactor_chained": chained, "reader_model": reader}

    @staticmethod
    def _judge_shape(r: ComparisonResult, cv: Value, pv: Value) -> None:
        """A value computed by a scaling law printed without its prefactor is judged on its shape only.
        Against one measurement: no verdict, and the prefactor the measurement implies. Against two or more:
        the one constant is fitted (least squares in log) and what is left is judged."""
        import math

        r.prefactor_model = cv.prefactor_model
        if cv.prefactor_chained:
            r.prefactor_note = (f"rests on {cv.prefactor_model}, a scaling law printed without its prefactor, "
                                "through other models: not judged")
        elif pv.scale != "linear" or cv.scale != "linear":
            r.prefactor_note = f"rests on {cv.prefactor_model}, printed without its prefactor, on a log scale: not judged"
        else:
            comp = r.computed_value if pv.is_table else [r.computed_value]
            printed = pv.printed_values if pv.is_table else [pv.printed]
            pairs = [(y, p.value) for y, p in zip(comp, printed)
                     if y is not None and p is not None and y != 0 and p.value / y > 0]
            if pairs:
                r.implied_prefactor = math.exp(sum(math.log(p / y) for y, p in pairs) / len(pairs))
            if len(pairs) < 2:
                r.prefactor_note = (f"{cv.prefactor_model} is printed without its prefactor; one value fixes the "
                                    "prefactor and leaves nothing to judge")
            else:
                C = r.implied_prefactor
                scaled = [None if y is None else C * y for y in comp]
                per = [P.Verdict.no_verdict if p is None or y is None else P.verdict(y, p)
                       for y, p in zip(scaled, printed)]
                r.computed_value = scaled
                r.difference = [None if y is None or p is None else y - p.value for y, p in zip(scaled, printed)]
                r.per_value = [v.value for v in per]
                r.verdict = P.combine(per).value
                r.prefactor_note = (f"{cv.prefactor_model} is printed without its prefactor; the prefactor is fitted "
                                    f"to the {len(pairs)} values ({C:.4g}) and the shape is judged")
                return
        r.verdict = P.Verdict.no_verdict.value
        r.difference = None
        if pv.is_table:
            r.per_value = [P.Verdict.no_verdict.value] * len(pv.values)

    @property
    def lineage(self):
        if self._lineage is None:
            from .lineage import Lineage

            self._lineage = Lineage({self.lr.id: self.lr})
        return self._lineage

    def _fitted_to(self, c) -> list[dict]:
        """The printed side of a comparison entered as a test, where the computed side is fitted to it."""
        if c.purpose != ComparisonPurpose.validation:
            return []
        sid = self.lr.id
        return self.lineage.fits(self.lineage.of(sid, [], [c.computed]), [f"{sid}/{c.printed}"])

    def _compare(self, c, vals: dict[str, Value]) -> ComparisonResult:
        r = self._compare_raw(c, vals)
        self._judge_fit(c, r, vals)
        r.miss = miss_of(r, vals.get(c.printed))
        return r

    @staticmethod
    def _judge_fit(c, r: ComparisonResult, vals: dict[str, Value]) -> None:
        """A model fitted to measured values is not expected to pass within their printed digits: measured
        values scatter about any fit. Only a value printed with an uncertainty (v ± u, an error bar) is judged;
        the others get no verdict. The residuals are reported for every value (DECISIONS, Fit quality)."""
        import math

        purpose = str(getattr(c.purpose, "value", c.purpose))
        if purpose not in ("fit_quality", "validation") or not r.ok or r.prefactor_model:
            return
        pv = vals.get(c.printed)
        if pv is None:
            return
        if purpose == "validation":  # a model against a measurement (DECISIONS, Validations against measurements)
            if pv.origin == Origin.measured.value and not pv.is_category:
                Builder._judge_measurement(r, pv)
            return
        table = pv.is_table
        printed = pv.printed_values if table else [pv.printed]
        comp = r.computed_value if table else [r.computed_value]
        if not isinstance(comp, list) or len(comp) != len(printed):
            return
        stated = [p is not None and p.has_precision and p.how in ("uncertainty", "figure_bar") for p in printed]
        res = [y - p.value for y, p in zip(comp, printed)
               if p is not None and isinstance(y, (int, float)) and isinstance(p.value, (int, float))]
        meas = [p.value for p in printed if p is not None and isinstance(p.value, (int, float))]
        fit = {"n": len(res), "with_uncertainty": sum(stated), "rms": None, "max_abs": None, "rms_of_range": None}
        if res:
            fit["rms"] = math.sqrt(sum(x * x for x in res) / len(res))
            fit["max_abs"] = max(abs(x) for x in res)
            span = (max(meas) - min(meas)) if len(meas) > 1 else 0.0
            fit["rms_of_range"] = fit["rms"] / span if span > 0 else None
        r.fit = fit
        if table:
            per = [v if s else P.Verdict.no_verdict.value for v, s in zip(r.per_value or [], stated)]
            r.per_value = per
            r.verdict = P.combine([P.Verdict(v) for v in per]).value
        elif not stated[0]:
            r.verdict = P.Verdict.no_verdict.value

    @staticmethod
    def _judge_measurement(r: ComparisonResult, pv: Value) -> None:
        """A validation against a measurement is judged only on the values printed with a spread (v ± u, a
        range, an error bar): a measurement's last digit is not its uncertainty, and no model of an experiment
        meets it. The others get no verdict word; their differences are reported all the same."""
        if pv.spread is not None:  # a curve with its own spread column is judged as a pair, as before
            return
        printed = pv.printed_values if pv.is_table else [pv.printed]
        stated = [p is not None and p.has_precision and p.how in ("uncertainty", "figure_bar", "range") for p in printed]
        if pv.is_table:
            if not isinstance(r.per_value, list) or len(r.per_value) != len(stated):
                return
            r.per_value = [v if s else P.Verdict.no_verdict.value for v, s in zip(r.per_value, stated)]
            r.verdict = P.combine([P.Verdict(v) for v in r.per_value]).value
        elif not stated[0]:
            r.verdict = P.Verdict.no_verdict.value
        n = sum(stated)
        kind = f" ({pv.spread_kind})" if pv.spread_kind and not pv.is_table else ""
        r.verdict_note = (f"judged against the spread the measurement prints{kind}" if n == len(stated) else
                          "a measurement printed without a spread: its difference is reported, without a verdict word" if n == 0
                          else f"a measurement: judged on the {n} of {len(stated)} values printed with a spread")

    def _reported_only(self, c) -> dict | None:
        """The data a comparison would need, where it or the value it is judged against is reported only."""
        d = next((d for d in self.rec.data if d.id == c.printed), None)
        need = c.reported_only or (d.reported_only if d is not None else None)
        return need.model_dump() if need is not None else None

    def _compare_raw(self, c, vals: dict[str, Value]) -> ComparisonResult:
        r = ComparisonResult(id=c.id, purpose=c.purpose.value, computed=c.computed, printed=c.printed, ok=False)
        cv, pv = vals.get(c.computed), vals.get(c.printed)
        if cv is None or pv is None:
            r.error = f"missing {'computed ' + c.computed if cv is None else ''} {'printed ' + c.printed if pv is None else ''}".strip()
            return r
        if cv.quantity != pv.quantity:
            r.error = f"quantities differ: {cv.quantity!r} vs {pv.quantity!r}"
            return r
        agree, notes = conditions_agree(cv.conditions, pv.conditions)
        if notes:
            r.conditions_note = "; ".join(notes)
        if self.registry:
            from .registry import one_sided

            r.one_sided = one_sided(pv.quantity, cv.conditions, pv.conditions, {**self.canon_extra, **self.canon}, self.registry) or None
        if not agree and not c.conditions_ok:
            r.error = f"conditions disagree and no label says why they may be compared: {r.conditions_note}"
            return r
        if pv.is_category or cv.is_category:  # labels: equal or not, never close (DECISIONS, Categorical results)
            if not (pv.is_category and cv.is_category):
                r.error = "a label can be compared only with a label"
                return r
            if sorted(pv.categories) != sorted(cv.categories):
                r.error = f"the labels come from different sets: {pv.categories} vs {cv.categories}"
                return r
            r.category = {"printed": pv.label, "computed": cv.label, "categories": list(pv.categories)}
            r.printed_text, r.computed_value = pv.label, cv.label
            r.verdict = (P.Verdict.no_verdict if cv.label is None or pv.label is None
                         else P.Verdict.reproduced if cv.label == pv.label else P.Verdict.not_reproduced).value
            r.ok = True
            return r
        try:
            if pv.is_table:
                if not cv.is_table:
                    r.error = "printed value is a table; computed is a scalar"
                    return r
                if getattr(c, "align_x", None) is not None:
                    from .align import align_curve_comparison, parse_max_shift

                    ax = c.align_x
                    if not (ax.basis or "").strip():
                        r.error = "align_x needs a non-empty `basis`"
                        return r
                    if not pv.index or not cv.index:
                        r.error = "align_x requires x index values on both curves"
                        return r
                    if cv.index_quantity != pv.index_quantity:
                        r.error = (f"the curves are indexed by different quantities: "
                                   f"{cv.index_quantity!r} vs {pv.index_quantity!r}")
                        return r
                    try:
                        max_sh = parse_max_shift(ax.max_shift, pv.index_unit)
                    except ValueError as e:
                        r.error = str(e)
                        return r
                    cx_conv = [None if x is None else U.convert(x, cv.index_unit, pv.index_unit) for x in cv.index]
                    cy_conv = [None if y is None else U.convert(y, cv.unit, pv.unit, cv.scale, pv.scale) for y in cv.values]
                    cse_conv = ([_convert_se(y, s, cv, pv) for y, s in zip(cv.values, cv.ses)] if cv.ses else None)
                    cspr_conv = (
                        [None if s is None else U.convert(s, cv.unit, pv.unit, cv.scale, pv.scale) for s in cv.spread]
                        if cv.spread is not None else None
                    )
                    al = align_curve_comparison(
                        cx_conv, cy_conv, cse_conv, cspr_conv, pv.index, pv.printed_values,
                        pv.printed_spread, max_sh, pv.index_unit, ax.basis,
                    )
                    r.alignment = al
                    r.printed_text = [p.text if p else None for p in pv.printed_values]
                    r.computed_value = al["aligned"]["computed_value"]
                    r.difference = al["aligned"]["difference"]
                    r.per_value = al["aligned"]["per_value"]
                    r.spread_per_value = al["aligned"].get("spread_per_value")
                    r.verdict = al["aligned"]["verdict"]
                else:
                    matched_indices: list[int] | None = None
                    if len(cv.values) != len(pv.values):
                        # Allow exact x-grid subset matching when computed curve covers every printed x identically
                        if cv.index and pv.index and cv.index_quantity == pv.index_quantity:
                            cx_conv = [None if x is None else U.convert(x, cv.index_unit, pv.index_unit) for x in cv.index]
                            idxs = []
                            for px in pv.index:
                                j = next((k for k, cx in enumerate(cx_conv)
                                          if px is not None and cx is not None
                                          and abs(cx - px) <= 1e-9 * max(abs(cx), abs(px), 1e-300)), None)
                                if j is None:
                                    idxs = []
                                    break
                                idxs.append(j)
                            if len(idxs) == len(pv.index):
                                matched_indices = idxs
                        if matched_indices is None:
                            r.error = "table lengths differ"
                            return r
                    else:
                        mismatch = _index_mismatch(cv, pv)
                        if mismatch:
                            r.error = mismatch
                            return r
                    sel_vals = [cv.values[i] for i in matched_indices] if matched_indices is not None else cv.values
                    sel_ses = (
                        [cv.ses[i] for i in matched_indices] if (matched_indices is not None and cv.ses)
                        else (cv.ses or [None] * len(sel_vals))
                    )
                    sel_spr = (
                        [cv.spread[i] for i in matched_indices] if (matched_indices is not None and cv.spread is not None)
                        else cv.spread
                    )
                    comp = [None if y is None else U.convert(y, cv.unit, pv.unit, cv.scale, pv.scale) for y in sel_vals]
                    ses = [_convert_se(y, s, cv, pv) for y, s in zip(sel_vals, sel_ses)]
                    diffs, per = [], []
                    for y, pp, s in zip(comp, pv.printed_values, ses):
                        if pp is None:
                            diffs.append(None)
                            per.append(P.Verdict.no_verdict.value)
                            continue
                        diffs.append(None if y is None else y - pp.value)
                        per.append(P.verdict(y, pp, se=s or 0.0).value)
                    spr_per: list[str] | None = None
                    if pv.printed_spread is not None:
                        if sel_spr is None:
                            r.error = "printed curve carries paired spread values, but computed curve has no spread"
                            return r
                        spr_comp = [None if s is None else U.convert(s, cv.unit, pv.unit, cv.scale, pv.scale) for s in sel_spr]
                        spr_per = []
                        for sv, sp_p in zip(spr_comp, pv.printed_spread):
                            if sp_p is None:
                                spr_per.append(P.Verdict.no_verdict.value)
                            else:
                                spr_per.append(P.verdict(sv, sp_p).value)
                        r.spread_per_value = spr_per
                    if cv.ses:
                        r.computed_se = ses
                    r.computed_value = comp
                    r.printed_text = [p.text if p else None for p in pv.printed_values]
                    r.difference = diffs
                    r.per_value = per
                    r.verdict = P.combine([P.Verdict(v) for v in (per + (spr_per or []))]).value
            else:
                if getattr(c, "align_x", None) is not None:
                    r.error = "align_x applies only to curve comparisons, not scalars"
                    return r
                if cv.value is None:
                    r.error = "computed value is missing"
                    return r
                y = U.convert(cv.value, cv.unit, pv.unit, cv.scale, pv.scale)
                se = _convert_se(cv.value, cv.se, cv, pv)
                r.computed_value = y
                r.computed_se = se
                r.printed_text = pv.printed.text if pv.printed else None
                if pv.printed is None:
                    r.verdict = P.Verdict.no_verdict.value
                else:
                    r.difference = y - pv.printed.value
                    r.verdict = P.verdict(y, pv.printed, se=se or 0.0).value
        except U.UnitError as e:
            r.error = str(e)
            return r
        r.reader_model = cv.reader_model
        if cv.prefactor_model:
            self._judge_shape(r, cv, pv)
        r.dof = self._comparison_dof(cv, pv)
        r.ok = True
        return r

    def _comparison_dof(self, cv: Value, pv: Value) -> dict[str, int]:
        """Derive input-origin and target counts strictly from the record's graph."""
        out_to_run: dict[str, Any] = {}
        for run in self.rec.runs:
            m = model_by_id(self.lr, run.model) if run.model else None
            syms = list(m.outputs) if m else list(run.outputs)
            for sym in syms:
                out_to_run[run.outputs.get(sym, f"{run.id}.{sym}")] = run
        data_by_id = {d.id: d for d in self.rec.data}
        added_by_id = {a.id: a for a in self.rec.added}
        added_ids = set(added_by_id)
        chosen: set[str] = set()
        measured: set[str] = set()
        added: set[str] = set()
        fitted: set[str] = set()
        visited_runs: set[str] = set()

        def walk(nid: str, *, is_root: bool = False) -> None:
            run = out_to_run.get(nid)
            if run is not None:
                if run.id in visited_runs:
                    return
                visited_runs.add(run.id)
                m = model_by_id(self.lr, run.model) if run.model else None
                if not is_root and m is not None and m.role == ModelRole.fit:
                    fitted.add(nid)
                    return
                for inp in run.inputs.values():
                    walk(inp)
                return
            if nid in added_ids:
                added.add(nid)
                if added_by_id[nid].fitted_to:
                    fitted.add(nid)
                return
            d = data_by_id.get(nid)
            if d is None:
                return
            if d.origin == Origin.assumed:
                added.add(nid)
            if d.origin == Origin.fitted or d.tuned_to is not None or d.fitted_to:
                fitted.add(nid)
            elif d.basis:  # set by the authors for a model: neither measured nor fitted
                chosen.add(nid)
            elif d.origin in (Origin.measured, Origin.reported):
                measured.add(nid)

        walk(cv.id, is_root=True)
        n_targets = 2 if (pv.is_table and pv.spread is not None) else 1
        dof = {
            "n_measured_inputs": len(measured),
            "n_added_inputs": len(added),
            "n_fitted_or_tuned_inputs": len(fitted),
            "n_independent_targets": n_targets,
        }
        if chosen:
            dof["n_chosen_inputs"] = len(chosen)
        return dof

    def evaluate(self, overrides: dict[str, str] | None = None) -> tuple[dict[str, Value], dict[str, RunResult], dict[str, ComparisonResult]]:
        vals = self._base_values(overrides)
        runs: dict[str, RunResult] = {}
        for level in self._run_levels():  # runs that wait on nothing unfinished are made together
            done = M.spread(lambda run: self._do_run(run, vals), level)
            for run, (rr, new) in zip(level, done):
                runs[run.id] = rr
                for k, v in new.items():
                    if k in vals:
                        rr.ok = False
                        rr.error = f"output id {k} collides with an existing node"
                    vals[k] = v
        fits = {c.id: self._fitted_to(c) for c in self.rec.comparisons}
        asked = self.rec.comparisons
        judged = [c.model_copy(update={"purpose": ComparisonPurpose.fit_quality}) if fits[c.id] else c for c in asked]
        needs = {c.id: self._reported_only(c) for c in asked}
        comps = {c.id: self._compare(c, vals) if not needs[c.id] else ComparisonResult(
            id=c.id, purpose=c.purpose.value, computed=c.computed, printed=c.printed, ok=False, reported_only=needs[c.id])
            for c in judged}
        for c, was in zip(judged, asked):
            if needs[c.id]:  # the corpus can only repeat it: no verdict (DECISIONS, Reported only)
                continue
            comps[c.id].fitted_to = fits[c.id]
            if fits[c.id]:  # entered as a test, against data the model is fitted to (DECISIONS, Fitting lineage)
                comps[c.id].purpose_declared = was.purpose.value
            waits = sorted({c.computed, c.printed} & self._skipped_values)
            before = self._skips
            if not waits:
                self._carry_rounding(c, comps[c.id], vals, baseline=not overrides)
                self._judge_fit(c, comps[c.id], vals)
            if waits or self._skips != before:  # a verdict that rests on a skipped run is not given
                r = comps[c.id]
                r.ok, r.verdict = False, None
                r.error = (f"{M.SKIPPED}needs {', '.join(waits)}, which the build skipped" if waits
                           else f"{M.SKIPPED}the runs that try its inputs' rounding were not all made")
        return vals, runs, comps

    # -- rounding of printed inputs (02-boxgraph.md, Verdicts) ---------------
    def _perturbed(self, run, vid: str, end: float, vals: dict[str, Value], oid: str):
        key = (run.id, vid, end, oid)
        if key not in self._rounding_runs:
            rr, new = self._do_run(run, {**vals, vid: replace(vals[vid], value=end)})
            v = new.get(oid) if rr.ok else None
            self._rounding_runs[key] = None if v is None else (v.values if v.is_table else v.value)
        return self._rounding_runs[key]

    def _carry_rounding(self, c, r: ComparisonResult, vals: dict[str, Value], baseline: bool) -> None:
        """A result that misses its printed precision by no more than ROUNDING_TRY_WITHIN is judged
        again with the range its printed inputs' rounding allows: each varied input at either end of
        its printed range, one at a time, the changes added up. Alternatives of added inputs reuse the
        baseline's range, so they run nothing more."""
        if not r.ok or r.verdict not in (P.Verdict.not_reproduced.value, P.Verdict.close.value):
            return
        if r.prefactor_model or r.alignment is not None:  # judged on shape or bounded alignment
            return
        cv, pv = vals[c.computed], vals[c.printed]
        if pv.is_table and len(cv.values) != len(pv.values):
            return
        run = next((x for x in self.rec.runs if x.id == cv.run), None) if cv.kind == "output" else None
        if run is None or not run.model:
            return
        model = model_by_id(self.lr, run.model)
        if model is None or model.stochastic:
            return
        table = pv.is_table
        printed = pv.printed_values if table else [pv.printed]
        comp = r.computed_value if table else [r.computed_value]
        near = [y is not None and p is not None and p.has_precision and p.value
                and abs(y - p.value) <= ROUNDING_TRY_WITHIN * abs(p.value) for y, p in zip(comp, printed)]
        if not any(near):
            r.input_rounding = {"varied": [], "band": None,
                                "note": f"not tried: the result is more than {ROUNDING_TRY_WITHIN:.0%} from the printed value"}
            return
        if baseline:
            varied = rounding_inputs(run.inputs, vals)
            y0 = cv.values if cv.is_table else [cv.value]
            half = [0.0] * len(y0)
            # the perturbed runs are independent: made together, then read below in order
            M.spread(lambda ve: self._perturbed(run, ve[0], ve[1], vals, cv.id),
                     [(vid, end) for vid in varied for end in (vals[vid].printed.lo, vals[vid].printed.hi)])
            for vid in varied:
                p = vals[vid].printed
                devs = [0.0] * len(y0)
                for end in (p.lo, p.hi):
                    out = self._perturbed(run, vid, end, vals, cv.id)
                    if out is None:
                        r.input_rounding = {"varied": varied, "band": None,
                                            "note": f"not tried: a run with {vid} at {end:g} failed"}
                        return
                    out = out if isinstance(out, list) else [out]
                    devs = [max(d, abs(a - b)) if a is not None and b is not None else d for d, a, b in zip(devs, out, y0)]
                half = [h + d for h, d in zip(half, devs)]
            self._rounding_half[c.id] = (half, varied)
            note = "each varied input at either end of its printed range, one at a time, the changes added up"
        elif c.id in self._rounding_half:
            half, varied = self._rounding_half[c.id]
            note = "the range of the baseline's inputs, carried to this alternative"
        else:
            return
        y0 = cv.values if cv.is_table else [cv.value]
        bands = []
        for y, h in zip(y0, half):
            if y is None:
                bands.append(None)
                continue
            a, b = (U.convert(q, cv.unit, pv.unit, cv.scale, pv.scale) for q in (y - h, y + h))
            bands.append((min(a, b), max(a, b)))
        ses = r.computed_se if table else [r.computed_se]
        per = []
        for y, p, bd, s in zip(comp, printed, bands, ses or [None] * len(comp)):
            per.append(P.Verdict.no_verdict if p is None else P.verdict(y, p, se=s or 0.0, band=bd))
        if table:
            r.per_value = [v.value for v in per]
            r.verdict = P.combine(per).value
        else:
            r.verdict = per[0].value
        r.input_rounding = {"varied": varied, "band": bands if table else bands[0], "note": note}

    def _refine(self, ref, vals: dict[str, Value]) -> dict:
        run = next((r for r in self.rec.runs if r.id == ref.run), None)
        out = {"id": ref.id, "run": ref.run, "setting": ref.setting, "factors": ref.factors, "mode": ref.mode,
               "output": ref.output, "tolerance": ref.tolerance, "tolerance_basis": ref.tolerance_basis,
               "tolerance_added": ref.tolerance_added}
        if run is None:
            out["error"] = f"unknown run {ref.run}"
            return out
        model = model_by_id(self.lr, run.model)
        base = dict(model.settings) if model else {}
        base.update(run.settings)
        if ref.setting not in base:
            out["error"] = f"setting {ref.setting!r} is not a setting of run {run.id}"
            return out
        if len(ref.factors) < 2 or 1 not in ref.factors:  # no step to judge, or no paper's setting to judge it from
            out["error"] = f"needs at least two factors, one of them 1 (the paper's own setting); got {ref.factors}"
            return out
        series = []
        for f in ref.factors:
            s0 = base[ref.setting]
            sv = s0 / f if ref.mode == "divide" else s0 * f
            if isinstance(s0, int) and ref.mode == "multiply":
                sv = int(round(sv))
            rr, new = self._do_run(run, vals, {ref.setting: sv})
            if not rr.ok:
                out["error"] = rr.error
                return out
            oid = rr.outputs.get(ref.output)
            v = new.get(oid)
            if v is None:
                out["error"] = f"run {run.id} has no output {ref.output!r}"
                return out
            value = v.values if v.is_table else v.value
            if value is None or (isinstance(value, list) and all(x is None for x in value)):
                out["error"] = f"run {run.id} gave no value for {ref.output!r} at {ref.setting} = {sv}"
                return out
            series.append({"factor": f, "setting": sv, "value": value})
        out["series"] = series
        try:
            rel, tval = parse_tolerance(ref.tolerance)
        except ValueError as e:
            out["error"] = str(e)
            return out

        def dist(a, b):
            if isinstance(a, list):
                ds = [dist(x, y) for x, y in zip(a, b) if x is not None and y is not None]
                return max(ds) if ds else float("nan")
            if rel:
                return abs(a - b) / max(abs(b), 1e-300)
            return abs(a - b)

        steps = [dist(series[i]["value"], series[i - 1]["value"]) for i in range(1, len(series))]
        out["changes"] = steps
        settled = bool(steps) and steps[-1] <= tval
        out["settles"] = settled
        # principle 8: the paper's result is the value at the paper's own setting (factor 1).
        # It belongs to the model only if the series settles AND that value is within the
        # tolerance of where the series settles; a result that changes as it is refined
        # belongs to the numerics, even if it settles somewhere else.
        first = next(x for x in series if x["factor"] == 1)
        out["shift"] = dist(first["value"], series[-1]["value"])
        out["belongs_to"] = "model" if settled and out["shift"] <= tval else "numerics"
        return out

    def _left_out(self) -> dict[str, str]:
        """Runs and comparisons that depend on a figure that could not be read (no source file and no
        saved reading): they are left out, not counted as errors of the record."""
        why: dict[str, str] = {}
        for d in self.rec.data:
            if d.figure and self.read_figure(d.figure).get("unavailable"):
                why[d.id] = f"{d.id} is read from figure {d.figure}, which could not be read without the source file"
        for r in self._run_order():
            src = next((why[i] for i in [*r.inputs.values(), *r.sweep.values()] if i in why), None)
            if src:
                why[r.id] = src
                for oid in r.outputs.values():
                    why[oid] = src
        for c in self.rec.comparisons:
            src = why.get(c.computed) or why.get(c.printed)
            if src:
                why[c.id] = src
        return why

    def build(self) -> RecordBuild:
        b = RecordBuild(source=self.rec.source.id, digest=self.lr.digest())
        read = self.read_figures(unit=b.source)  # first, and together: the values read from them come next
        try:
            vals, runs, comps = self.evaluate()
        except BuildError as e:
            b.problems.append(str(e))
            return b
        for fid, res in read.items():
            b.figures[fid] = res
            for e in res["errors"]:
                if M.is_skip(e):
                    M.active().skip("figure", f"{b.source}/{fid}", M.reason(e))
                (b.incomplete if M.is_skip(e) else b.problems).append(f"figure {fid}: {e}")
            b.warnings += [f"figure {fid}: {n}" for n in res["notes"]]
        for fid in sorted(self.figures):
            twice = self.second_reading(fid)
            if twice is not None:
                b.figures[fid] = {**b.figures[fid], "second_reading": twice}
        b.values, b.runs, b.comparisons = vals, runs, comps
        left_out = self._left_out()
        for rr in runs.values():
            if rr.id in left_out:
                b.warnings.append(f"run {rr.id}: left out: {left_out[rr.id]}")
            elif not rr.ok:
                (b.incomplete if M.is_skip(rr.error) else b.problems).append(f"run {rr.id}: {rr.error}")
            b.warnings += [f"run {rr.id}: {n}" for n in rr.notes]
        for cr in comps.values():
            if cr.id in left_out:
                b.warnings.append(f"comparison {cr.id}: left out: {left_out[cr.id]}")
                cr.ok, cr.verdict, cr.error = False, None, f"left out: {left_out[cr.id]}"
            elif not cr.ok and not cr.reported_only:
                (b.incomplete if M.is_skip(cr.error) else b.problems).append(f"comparison {cr.id}: {cr.error}")
            if cr.one_sided:  # a warning first; the verdict is kept (DECISIONS, Quantity registry)
                b.warnings.append(f"comparison {cr.id}: {', '.join(cr.one_sided)}, which its quantity requires, "
                                  f"is named on one side only")
        for ref in self.rec.refinements:
            b.refinements[ref.id] = self._refine(ref, vals)
            if "error" in b.refinements[ref.id]:
                err = b.refinements[ref.id]["error"]
                (b.incomplete if M.is_skip(err) else b.problems).append(f"refinement {ref.id}: {err}")
        # alternatives of added inputs: one at a time (06 decision), only those used by some run
        used = {vid for r in self.rec.runs for vid in r.inputs.values()}
        for a in sorted(self.rec.added, key=lambda x: x.id):
            if a.id not in used:
                continue
            for alt in sorted(a.alternatives, key=str):
                before = self._skips
                _, aruns, acomps = self.evaluate({a.id: alt})
                if self._skips != before:  # verdicts under this alternative would rest on runs not made
                    b.incomplete.append(f"alternative {a.id} = {alt}: {M.active().why_skipped()}")
                    continue
                changes = []
                for cid, cr in sorted(comps.items()):
                    ac = acomps.get(cid)
                    if ac is None:
                        continue
                    if ac.verdict != cr.verdict:
                        changes.append({"comparison": cid, "baseline": cr.verdict, "alternative": ac.verdict,
                                        "computed": ac.computed_value})
                b.alternatives.append({"added": a.id, "baseline": a.printed, "alternative": alt,
                                       "verdict_changes": changes,
                                       "failed_runs": sorted(r.id for r in aruns.values() if not r.ok)})
        return b
