"""Cycle consistency of declared state schemes (DECISIONS, Cycle consistency).

A model may declare its state graph and the rate of each step. Around every closed cycle of the graph,
detailed balance asks that the product of the rates one way round equal the product the other way. The
build checks it at the points the model gives. An imbalance is a question about the model, not a verdict:
an irreversible step is often a deliberate approximation, and a model may name what drives its cycles.
"""

from __future__ import annotations

import math

import networkx as nx
import sympy as sp

REL = 1e-9


class SchemeError(ValueError):
    pass


def rates(scheme) -> dict[tuple[str, str], sp.Expr]:
    out = {}
    for t in scheme.transitions:
        try:
            out[(t.from_, t.to)] = sp.sympify(t.rate, locals={s: sp.Symbol(s) for p in scheme.at for s in p})
        except (sp.SympifyError, SyntaxError, TypeError) as e:
            raise SchemeError(f"rate {t.from_} -> {t.to} cannot be read: {e}") from None
    return out


def problems(scheme) -> list[str]:
    """What stops a scheme from being checked."""
    out = []
    states = set(scheme.states)
    if len(states) != len(scheme.states):
        out.append("a state is listed twice")
    seen = set()
    for t in scheme.transitions:
        for s in (t.from_, t.to):
            if s not in states:
                out.append(f"transition {t.from_} -> {t.to} names unknown state {s!r}")
        if (t.from_, t.to) in seen:
            out.append(f"transition {t.from_} -> {t.to} is given twice")
        seen.add((t.from_, t.to))
    if not scheme.at:
        out.append("needs at least one point to check its cycles at (`at`)")
    try:
        for (a, b), expr in sorted(rates(scheme).items()):
            for i, p in enumerate(scheme.at):
                miss = sorted(str(s) for s in expr.free_symbols if str(s) not in p)
                if miss:
                    out.append(f"rate {a} -> {b} uses {', '.join(miss)}, which point {i + 1} of `at` does not give")
    except SchemeError as e:
        out.append(str(e))
    return out


def check(scheme) -> list[dict]:
    """One entry per closed cycle: balanced at every point, or the point where the two products differ most."""
    rs = rates(scheme)
    G = nx.Graph()
    G.add_nodes_from(sorted(scheme.states))
    G.add_edges_from(sorted({tuple(sorted(k)) for k in rs}))
    out = []
    for cyc in sorted(_canonical(c) for c in nx.cycle_basis(G)):
        steps = list(zip(cyc, [*cyc[1:], cyc[0]]))
        worst = None
        for p in scheme.at:
            subs = {sp.Symbol(k): v for k, v in p.items()}
            fwd = math.prod(float(rs[s].subs(subs)) if s in rs else 0.0 for s in steps)
            bwd = math.prod(float(rs[(b, a)].subs(subs)) if (b, a) in rs else 0.0 for a, b in steps)
            gap = abs(fwd - bwd) / max(abs(fwd), abs(bwd), 1e-300)
            if worst is None or gap > worst[0]:
                worst = (gap, p, fwd, bwd)
        gap, p, fwd, bwd = worst
        missing = sorted(f"{a} -> {b}" for a, b in [*steps, *[(b, a) for a, b in steps]] if (a, b) in rs and (b, a) not in rs)
        status = "balanced" if gap <= REL else "driven" if scheme.driven_by else "unbalanced"
        out.append({"cycle": list(cyc), "status": status, "points": len(scheme.at), "at": dict(sorted(p.items())),
                    "forward": fwd, "backward": bwd, "irreversible": missing, "driven_by": scheme.driven_by})
    return out


def _canonical(cycle: list[str]) -> tuple[str, ...]:
    """A cycle from its least state, in the direction of its lesser neighbour: the same cycle is always written one way."""
    i = cycle.index(min(cycle))
    c = cycle[i:] + cycle[:i]
    return tuple(c) if len(c) < 3 or c[1] < c[-1] else (c[0], *reversed(c[1:]))
