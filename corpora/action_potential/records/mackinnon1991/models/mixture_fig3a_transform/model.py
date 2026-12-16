"""The Fig. 3a legend's transformation of Eq. 3: U is plotted against X = U [T]. Multiplying
Eq. 3 by (K_n + [T])/K_n gives the printed form; both say U = R([T]) + f_mut^n K_n/(K_n + [T]).
Given X, U solves U = Eq. 3 at [T] = X/U, with R over i = n-2, n-1 as in the legend and
f_wt = 1 - f_mut. With f_mut = 1 the hybrids vanish (F_i = 0 for i < n) and U = 1 - X/K_n.

U - Eq3(X/U) is negative as U -> 0 when X exceeds the sum of F_i K_i (always so for the
plotted range) and positive at U = 1, so the root in (0, 1] is found by bisection.
"""

import importlib.util
import pathlib

_path = pathlib.Path(__file__).resolve().parent.parent / "mixture_eq3_fig3" / "model.py"
_spec = importlib.util.spec_from_file_location("mackinnon1991_mixture_eq3_fig3", _path)
_eq3 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_eq3)


def run(inputs, settings):
    n = int(round(inputs["n"]))
    fm, Kn, Kn1, Kn2, X = inputs["fmut"], inputs["Kn"], inputs["Kn1"], inputs["Kn2"], inputs["X"]
    if X <= 0:
        return {"U": 1.0 if fm == 1 else _eq3.parts(n, fm, Kn, Kn1, Kn2, 0.0)[0]}

    def h(U):
        return U - _eq3.parts(n, fm, Kn, Kn1, Kn2, X / U)[0]

    lo, hi = 1e-9, 1.0
    if h(lo) >= 0 or h(hi) <= 0:
        raise ValueError("no root of the Fig. 3a transformation in (0, 1] for this X")
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if h(mid) > 0:
            hi = mid
        else:
            lo = mid
    return {"U": 0.5 * (lo + hi)}
