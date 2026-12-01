import importlib.util
import os

import numpy as np

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "novikova2013_equilibria_eq7", os.path.join(_here, "..", "equilibria_eq7", "model.py"))
_eq = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_eq)


def run(inputs, settings):
    Phi, g = inputs["Phi"], inputs["gamma"]
    Nt = int(round(inputs["Nt"]))
    pc, ps = inputs["phi_c"], inputs["phi_s"]
    n = int(settings.get("n_samples", 1000))
    rng = np.random.default_rng(int(settings.get("seed", 1)))
    # start every trajectory at the stable mean-field cluster size (rounded): the paper does
    # not state Ni for Fig. 5
    _, Ns = _eq.roots(Phi, Nt, g, pc, ps)
    i0 = max(1, int(round(Ns)))
    idx = np.arange(0, Nt + 1, dtype=float)
    with np.errstate(divide="ignore", over="ignore", invalid="ignore"):
        x = np.where(idx > 0, Phi / np.maximum(idx, 1), 0.0)
        r = np.where(idx > 0, idx * (np.exp(np.minimum(-(x - pc), 700)) + np.exp(np.minimum(x - ps, 700))), 0.0)
    gr = g * (Nt - idx)
    state = np.full(n, i0, dtype=np.int64)
    t = np.zeros(n)
    alive = np.ones(n, dtype=bool)
    while alive.any():
        s = state[alive]
        ru, rb = r[s], gr[s]
        tot = ru + rb
        t[alive] += rng.exponential(1.0, size=s.size) / tot
        down = rng.random(s.size) * tot < ru
        s = s + np.where(down, -1, 1)
        state[alive] = s
        alive[alive] = s > 0
    return {"tau": float(t.mean()) / inputs["k0"]}
