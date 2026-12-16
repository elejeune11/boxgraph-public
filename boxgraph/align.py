"""Alignment-aware curve comparison with explicit bounded x-axis shifts (02-boxgraph.md, principle 4).

Always computes and reports BOTH the unshifted (`unaligned`) comparison and the
optimal bounded-shift (`aligned`) comparison, with inferred shift, bound-hit
status, and an `aligned_only` flag whenever a curve reproduces only after
shifting. Nothing is shifted silently and points outside the computed curve's
domain are never extrapolated.
"""

from __future__ import annotations

import math
from typing import Any

from . import precision as P
from . import units as U

_VERDICT_RANK = {
    P.Verdict.reproduced.value: 0,
    P.Verdict.close.value: 1,
    P.Verdict.no_verdict.value: 2,
    P.Verdict.not_reproduced.value: 3,
}


def parse_max_shift(max_shift: str, target_unit: str) -> float:
    """Parse an align_x `max_shift` string (e.g. '0.5 s') into `target_unit`.
    Raises ValueError on malformed, negative, or dimensionally incompatible values."""
    text = str(max_shift or "").strip()
    if not text:
        raise ValueError("align_x max_shift is empty")
    try:
        tu = U.parse_unit(target_unit)
    except U.UnitError as e:
        raise ValueError(f"align_x: {e}") from None
    try:
        q = U.ureg.Quantity(U._clean(text))
    except Exception as e:  # noqa: BLE001
        raise ValueError(f"align_x max_shift {max_shift!r} cannot be parsed: {e}") from None
    if isinstance(q, (int, float)):
        val = float(q)
        if tu.dimensionality != U.ureg.dimensionless.dimensionality:
            raise ValueError(
                f"align_x max_shift {max_shift!r} has no unit, but curve x axis has unit {target_unit!r}"
            )
    else:
        if q.dimensionality != tu.dimensionality:
            raise ValueError(
                f"align_x max_shift {max_shift!r} has dimension {q.dimensionality}, "
                f"incompatible with curve x axis unit {target_unit!r} ({tu.dimensionality})"
            )
        val = float(q.to(tu).magnitude)
    if not math.isfinite(val) or val < 0.0:
        raise ValueError(f"align_x max_shift must be a finite non-negative value (got {max_shift!r})")
    return val


def interp_series(xs: list[float], ys: list[float | None], qx: float) -> float | None:
    """Piecewise-linear interpolation on sorted (xs, ys); returns None outside [xs[0], xs[-1]]."""
    pts = sorted((x, y) for x, y in zip(xs, ys) if x is not None and y is not None)
    if not pts:
        return None
    span = max(abs(pts[-1][0] - pts[0][0]), abs(pts[0][0]), abs(pts[-1][0]), 1.0)
    tol = 1e-9 * span
    if qx < pts[0][0] - tol or qx > pts[-1][0] + tol:
        return None
    if qx <= pts[0][0] + tol:
        return pts[0][1]
    if qx >= pts[-1][0] - tol:
        return pts[-1][1]
    # Binary search
    lo, hi = 0, len(pts) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if pts[mid][0] <= qx:
            lo = mid
        else:
            hi = mid
    x0, y0 = pts[lo]
    x1, y1 = pts[hi]
    if abs(x1 - x0) <= 1e-300:
        return y0
    t = (qx - x0) / (x1 - x0)
    return y0 + t * (y1 - y0)


def _eval_at_shift(
    cx: list[float],
    cy: list[float | None],
    cse: list[float | None] | None,
    cspr: list[float | None] | None,
    px: list[float | None],
    p_printed: list[P.Printed | None],
    p_spread: list[P.Printed | None] | None,
    shift: float,
) -> dict[str, Any]:
    """Evaluate computed curve shifted by +shift (i.e., sampled at x_p - shift) against printed points.

    Points whose shifted coordinate falls outside `[cx[0], cx[-1]]` are never extrapolated; they
    are marked `no_verdict` provided at least half of the valid printed points overlap.
    """
    comp: list[float | None] = []
    diffs: list[float | None] = []
    per: list[str] = []
    spr_per: list[str] | None = [] if p_spread is not None else None
    sq_errs: list[float] = []
    norm_sq_sum = 0.0
    n_valid = sum(1 for x_i, pp in zip(px, p_printed) if x_i is not None and pp is not None)
    min_overlap = n_valid if n_valid <= 2 else max(2, math.ceil(0.5 * n_valid))
    n_matched = 0
    n_loss_terms = 0
    n_missing_spread = 0

    for i, (x_i, pp) in enumerate(zip(px, p_printed)):
        if x_i is None or pp is None:
            comp.append(None)
            diffs.append(None)
            per.append(P.Verdict.no_verdict.value)
            if spr_per is not None:
                spr_per.append(P.Verdict.no_verdict.value)
            continue
        qx = x_i - shift
        y_hat = interp_series(cx, cy, qx)
        se_hat = interp_series(cx, cse, qx) if cse is not None else 0.0
        comp.append(y_hat)
        if y_hat is None:
            diffs.append(None)
            per.append(P.Verdict.no_verdict.value)
        else:
            n_matched += 1
            n_loss_terms += 1
            d = y_hat - pp.value
            diffs.append(d)
            sq_errs.append(d * d)
            per.append(P.verdict(y_hat, pp, se=se_hat or 0.0).value)
            half = ((pp.hi - pp.lo) / 2.0) if pp.has_precision else max(abs(pp.value) * 0.05, 1e-6)
            norm_sq_sum += (d / max(half, 1e-12)) ** 2

        if spr_per is not None and p_spread is not None:
            sp_p = p_spread[i]
            if sp_p is None:
                spr_per.append(P.Verdict.no_verdict.value)
            elif cspr is None:
                n_missing_spread += 1
                spr_per.append(P.Verdict.not_reproduced.value)
            else:
                s_hat = interp_series(cx, cspr, qx)
                if s_hat is None:
                    spr_per.append(P.Verdict.no_verdict.value)
                else:
                    n_loss_terms += 1
                    spr_per.append(P.verdict(s_hat, sp_p).value)
                    sd = s_hat - sp_p.value
                    shalf = ((sp_p.hi - sp_p.lo) / 2.0) if sp_p.has_precision else max(abs(sp_p.value) * 0.05, 1e-6)
                    norm_sq_sum += (sd / max(shalf, 1e-12)) ** 2

    under_overlap = max(0, min_overlap - n_matched) + n_missing_spread
    all_per = per + (spr_per or [])
    if under_overlap > 0 or n_matched == 0:
        overall = P.Verdict.not_reproduced.value
    else:
        overall = P.combine([P.Verdict(v) for v in all_per]).value
    rmse = math.sqrt(sum(sq_errs) / len(sq_errs)) if sq_errs else None
    n_not = sum(1 for v in all_per if v == P.Verdict.not_reproduced.value)
    mean_norm_sq = norm_sq_sum / max(n_loss_terms, 1)
    frac_not = n_not / max(n_loss_terms, 1)
    return {
        "shift": shift,
        "verdict": overall,
        "per_value": per,
        "spread_per_value": spr_per,
        "computed_value": comp,
        "difference": diffs,
        "rmse": rmse,
        "n_overlap": n_matched,
        "n_total": n_valid,
        "_score": (under_overlap, _VERDICT_RANK.get(overall, 9), frac_not, mean_norm_sq, abs(shift)),
        "_loss": mean_norm_sq + 1e6 * under_overlap,
    }


def align_curve_comparison(
    cx: list[float],
    cy: list[float | None],
    cse: list[float | None] | None,
    cspr: list[float | None] | None,
    px: list[float | None],
    p_printed: list[P.Printed | None],
    p_spread: list[P.Printed | None] | None,
    max_shift: float,
    unit: str,
    basis: str,
    grid_points: int = 201,
) -> dict[str, Any]:
    """Compare two curves with an explicit bounded x-axis shift in [-max_shift, +max_shift].

    Returns both `unaligned` (shift = 0) and `aligned` (optimal shift), along with
    `shift`, `hit_bound`, and `aligned_only`.
    """
    unaligned = _eval_at_shift(cx, cy, cse, cspr, px, p_printed, p_spread, 0.0)
    if max_shift <= 0.0:
        best = unaligned
    else:
        n = max(3, grid_points | 1)  # odd so 0.0 is always included
        step = (2.0 * max_shift) / (n - 1)
        grid = [-max_shift + i * step for i in range(n)]
        grid[n // 2] = 0.0
        evals = [_eval_at_shift(cx, cy, cse, cspr, px, p_printed, p_spread, s) for s in grid]
        best_idx = min(range(len(evals)), key=lambda i: evals[i]["_score"])
        best = evals[best_idx]

        # Deterministic golden-section local refinement on continuous loss around best grid point
        lo = grid[max(0, best_idx - 1)]
        hi = grid[min(len(grid) - 1, best_idx + 1)]
        phi = (math.sqrt(5.0) - 1.0) / 2.0
        c = hi - phi * (hi - lo)
        d = lo + phi * (hi - lo)
        ec = _eval_at_shift(cx, cy, cse, cspr, px, p_printed, p_spread, c)
        ed = _eval_at_shift(cx, cy, cse, cspr, px, p_printed, p_spread, d)
        for cand in (ec, ed):
            if cand["_score"] < best["_score"]:
                best = cand
        for _ in range(25):
            if ec["_loss"] <= ed["_loss"]:
                hi, d, ed = d, c, ec
                c = hi - phi * (hi - lo)
                ec = _eval_at_shift(cx, cy, cse, cspr, px, p_printed, p_spread, c)
                if ec["_score"] < best["_score"]:
                    best = ec
            else:
                lo, c, ec = c, d, ed
                d = lo + phi * (hi - lo)
                ed = _eval_at_shift(cx, cy, cse, cspr, px, p_printed, p_spread, d)
                if ed["_score"] < best["_score"]:
                    best = ed

    best_shift = float(best["shift"])
    if abs(best_shift) <= 1e-12 * max(max_shift, 1.0):
        best_shift = 0.0
    hit_bound = max_shift > 0.0 and abs(abs(best_shift) - max_shift) <= 1e-5 * max_shift

    def _public(d: dict[str, Any]) -> dict[str, Any]:
        out = {k: v for k, v in d.items() if not k.startswith("_")}
        if out.get("spread_per_value") is None:
            out.pop("spread_per_value", None)
        return out

    u_pub = _public(unaligned)
    a_pub = _public(best)
    a_pub["shift"] = best_shift
    a_pub["unit"] = unit
    a_pub["max_shift"] = max_shift
    a_pub["hit_bound"] = hit_bound

    aligned_only = (
        (a_pub["verdict"] == P.Verdict.reproduced.value and u_pub["verdict"] != P.Verdict.reproduced.value)
        or (a_pub["verdict"] == P.Verdict.close.value and u_pub["verdict"] == P.Verdict.not_reproduced.value)
    )
    return {
        "basis": basis,
        "max_shift": max_shift,
        "unit": unit,
        "shift": best_shift,
        "hit_bound": hit_bound,
        "aligned_only": aligned_only,
        "unaligned": u_pub,
        "aligned": a_pub,
    }
