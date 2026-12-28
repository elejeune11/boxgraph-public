"""What a build plans, how far it is, how long each unit took, and when it must stop.

A build's units are the things it iterates over: each record's runs and figure readings, each
relation test, each validation, and a few named stages. One Monitor is active per build; the
engine reports to it and asks it how much time is left (DECISIONS, An observable build).
With no build active, a monitor that plans nothing and never stops stands in.
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
import threading
import time
from contextlib import contextmanager
from pathlib import Path

SKIPPED = "skipped: "  # how an error names a unit the build did not run; never a problem of the record


def is_skip(error: str | None) -> bool:
    """Whether a message reports something the build skipped, however it was wrapped on the way."""
    return bool(error) and SKIPPED in str(error)


def reason(error: str) -> str:
    """The message from its skip marker on."""
    return str(error)[str(error).index(SKIPPED):]


def _clock(seconds: float) -> str:
    s = int(seconds)
    return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60}:{s % 60:02d}"


def _secs(seconds: float) -> str:
    return f"{seconds:.0f} s" if seconds >= 10 else f"{seconds:.1f} s"


def partial_note(syn: dict) -> str | None:
    """What a partial build says of itself on every product (DECISIONS, An observable build)."""
    b = syn.get("build") or {}
    if not b.get("partial"):
        return None
    n = len(b.get("skipped") or [])
    return (f"Partial build: {n} {'unit was' if n == 1 else 'units were'} skipped ({b.get('why')}). Verdicts that "
            f"rest on them are missing and the tallies are incomplete. Not for publication.")


class Monitor:
    """The plan, the progress, the timings and the deadline of one build."""

    def __init__(self, budget_minutes: float | None = None, log=None, interval: float = 30.0,
                 ledger: Path | None = None, workers: int = 1):
        self.t0 = time.monotonic()
        self.workers = max(1, int(workers))
        self.slots = threading.BoundedSemaphore(self.workers)  # model processes alive at one time
        self.figure_slots = threading.BoundedSemaphore(self.workers)  # figure readings in hand at one time
        self.budget_minutes = budget_minutes
        self.deadline = None if budget_minutes is None else self.t0 + 60.0 * budget_minutes
        self.stop_reason: str | None = None
        self.log = log  # a function of one line, or None for a silent build
        self.interval = interval
        self.ledger_path = ledger
        self.ledger = self._read_ledger()
        self.planned: dict[str, dict[str, str]] = {}  # kind -> name -> digest of what the unit rests on
        self.seconds: dict[tuple[str, str], float] = {}
        self.misses: dict[tuple[str, str], int] = {}  # uncached executions inside the unit
        self.finished: set[tuple[str, str]] = set()
        self.skipped: dict[tuple[str, str], str] = {}
        self.running: dict[int, tuple[str, str, float]] = {}
        self._local = threading.local()
        self._lock = threading.Lock()
        self._ticker: threading.Thread | None = None
        self._end = threading.Event()

    # -- the ledger: what earlier builds with this cache finished, and how long each took ----------
    def _read_ledger(self) -> dict:
        try:
            return json.loads(self.ledger_path.read_text()) if self.ledger_path else {}
        except (OSError, ValueError):
            return {}

    def save_ledger(self) -> None:
        if self.ledger_path is None:
            return
        with self._lock:
            units = dict(self._read_ledger())  # another build may have written since
            for (kind, name) in sorted(self.finished):
                if (kind, name) in self.skipped or name not in self.planned.get(kind, {}):
                    continue
                old = units.get(f"{kind}:{name}", {})
                ran = self.misses.get((kind, name), 0) > 0
                units[f"{kind}:{name}"] = {
                    "digest": self.planned[kind][name],
                    "seconds": round(self.seconds.get((kind, name), 0.0), 3) if ran or "seconds" not in old else old["seconds"],
                }
            self.ledger = units
        self.ledger_path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=self.ledger_path.parent, prefix=self.ledger_path.name + ".tmp")
        with os.fdopen(fd, "w") as f:
            json.dump(units, f, indent=0, sort_keys=True)
        os.replace(tmp, self.ledger_path)

    # -- the plan ------------------------------------------------------------------------------
    def plan(self, kind: str, name: str, digest: str = "") -> None:
        self.planned.setdefault(kind, {})[name] = digest

    def known(self, kind: str, name: str) -> bool:
        """Whether an earlier build with this cache finished this unit on the same records."""
        e = self.ledger.get(f"{kind}:{name}")
        return bool(e) and e.get("digest") == self.planned.get(kind, {}).get(name)

    def plan_summary(self) -> dict:
        kinds = {}
        for kind in sorted(self.planned):
            names = self.planned[kind]
            kinds[kind] = {"planned": len(names), "cached": sum(1 for n in names if self.known(kind, n))}
        total = sum(k["planned"] for k in kinds.values())
        cached = sum(k["cached"] for k in kinds.values())
        timed = [self.ledger[f"{k}:{n}"]["seconds"] for k in self.planned for n in self.planned[k]
                 if not self.known(k, n) and f"{k}:{n}" in self.ledger]
        return {"planned": total, "cached": cached, "kinds": kinds,
                "last_time_seconds": round(sum(timed), 1), "never_timed": total - cached - len(timed)}

    def announce(self) -> None:
        s = self.plan_summary()
        parts = ", ".join(f"{v['planned']} {k}s ({v['cached']} cached)" for k, v in s["kinds"].items())
        self._say(f"planned: {s['planned']} units, {s['cached']} cached: {parts}")
        if s["planned"] > s["cached"]:
            est = (f"{_clock(s['last_time_seconds'])} when last run" + (f"; {s['never_timed']} never timed" if s["never_timed"] else "")
                   if s["last_time_seconds"] else "never timed")
            self._say(f"to run: {s['planned'] - s['cached']} units ({est})"
                      + (f"; budget {self.budget_minutes:g} min" if self.budget_minutes is not None else ""))

    # -- units ---------------------------------------------------------------------------------
    @contextmanager
    def unit(self, kind: str, name: str):
        """Time one unit of work. A unit entered again (a run repeated under an alternative, say)
        adds to its time and is counted once."""
        key, t = (kind, name), time.monotonic()
        outer = getattr(self._local, "unit", None)
        self._local.unit = key
        ident = threading.get_ident()
        with self._lock:
            if outer is None:
                self.running[ident] = (kind, name, t)
        try:
            yield
        finally:
            self._local.unit = outer
            with self._lock:
                self.seconds[key] = self.seconds.get(key, 0.0) + time.monotonic() - t
                self.finished.add(key)
                if outer is None:
                    self.running.pop(ident, None)

    def miss(self) -> None:
        """An execution that the cache did not hold, inside the current unit."""
        key = getattr(self._local, "unit", None)
        if key is not None:
            with self._lock:
                self.misses[key] = self.misses.get(key, 0) + 1

    def skip(self, kind: str, name: str, why: str) -> None:
        with self._lock:
            self.skipped.setdefault((kind, name), why)

    # -- the deadline --------------------------------------------------------------------------
    def stop(self, reason: str = "the build was stopped") -> None:
        if self.stop_reason is None:
            self.stop_reason = reason

    def remaining(self) -> float | None:
        """Seconds left for work the cache does not hold; None when there is no limit."""
        if self.stop_reason is not None:
            return 0.0
        return None if self.deadline is None else max(0.0, self.deadline - time.monotonic())

    def why_skipped(self) -> str:
        if self.stop_reason is not None:
            return SKIPPED + self.stop_reason
        return SKIPPED + f"over the build's budget of {self.budget_minutes:g} min"

    # -- reporting -----------------------------------------------------------------------------
    def _say(self, line: str) -> None:
        if self.log is not None:
            self.log(f"[{_clock(time.monotonic() - self.t0):>7}] {line}")

    def counts(self) -> dict:
        with self._lock:
            done = {k: sum(1 for n in names if (k, n) in self.finished and (k, n) not in self.skipped)
                    for k, names in self.planned.items()}
            skipped = {k: sum(1 for n in names if (k, n) in self.skipped) for k, names in self.planned.items()}
        return {"planned": sum(len(n) for n in self.planned.values()), "done": sum(done.values()),
                "skipped": sum(skipped.values()), "by_kind": {k: {"planned": len(self.planned[k]), "done": done[k],
                                                                  "skipped": skipped[k]} for k in sorted(self.planned)}}

    def slowest(self, n: int = 10) -> list[dict]:
        with self._lock:
            rows = sorted(self.seconds.items(), key=lambda kv: (-kv[1], kv[0]))[:n]
            return [{"kind": k, "unit": name, "seconds": round(s, 3), "uncached": self.misses.get((k, name), 0)}
                    for (k, name), s in rows]

    def timings(self) -> list[dict]:
        return self.slowest(n=len(self.seconds))

    def progress(self) -> None:
        c, now = self.counts(), time.monotonic()
        with self._lock:
            running = sorted(self.running.values(), key=lambda r: r[2])
        line = f"{c['done']}/{c['planned']} done"
        if c["skipped"]:
            line += f", {c['skipped']} skipped"
        if running:
            line += "; running: " + ", ".join(f"{n} ({_secs(now - t)})" for _, n, t in running[:4])
        slow = [r for r in self.slowest(3) if r["seconds"] >= 1]
        if slow:
            line += "; slowest so far: " + ", ".join(f"{r['unit']} ({_secs(r['seconds'])})" for r in slow)
        self._say(line)

    def start(self) -> None:
        """Announce the plan and report progress at intervals until finish()."""
        self.announce()
        if self.log is None or self.interval <= 0:
            return

        def tick():
            while not self._end.wait(self.interval):
                self.progress()
                self.save_ledger()

        self._ticker = threading.Thread(target=tick, daemon=True)
        self._ticker.start()

    def finish(self) -> None:
        self._end.set()
        if self._ticker is not None:
            self._ticker.join(timeout=5)
        self.save_ledger()
        c = self.counts()
        line = f"{c['done']}/{c['planned']} done"
        if c["skipped"]:
            line += f", {c['skipped']} skipped ({self.why_skipped()[len(SKIPPED):]})"
        self._say(line + f" in {_clock(time.monotonic() - self.t0)}")

    def summary(self) -> dict:
        """What the build did, for the Synthesis: the plan, what was skipped and why."""
        c = self.counts()
        with self._lock:
            skipped = [{"kind": k, "unit": n, "why": why[len(SKIPPED):] if why.startswith(SKIPPED) else why}
                       for (k, n), why in sorted(self.skipped.items())]
        return {"planned": c["planned"], "done": c["done"], "by_kind": c["by_kind"], "skipped": skipped,
                "budget_minutes": self.budget_minutes, "stopped": self.stop_reason}


_IDLE = Monitor()
_ACTIVE: Monitor = _IDLE


def active() -> Monitor:
    return _ACTIVE


@contextmanager
def use(m: Monitor):
    """Make `m` the monitor the engine reports to, for the length of one build."""
    global _ACTIVE
    old, _ACTIVE = _ACTIVE, m
    try:
        yield m
    finally:
        _ACTIVE = old


def spread(fn, items: list) -> list:
    """fn over items, in order, on as many threads as the build has workers. The threads only wait
    for model processes, whose number the monitor's slots cap, so spreading may be nested."""
    n = min(active().workers, len(items))
    if n <= 1:
        return [fn(x) for x in items]
    from concurrent.futures import ThreadPoolExecutor

    with ThreadPoolExecutor(max_workers=n) as ex:
        return list(ex.map(fn, items))


def stderr_log(line: str) -> None:
    print(line, file=sys.stderr, flush=True)
