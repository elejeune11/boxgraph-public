# Adapter (our code) for the released StochasticHH_ObjectOriented.py (ModelDB 144499), read from
# $BOXGRAPH_SOURCE. The file is Python 2: two kinds of line do not parse in Python 3, the `print "..."`
# statements in Neuron.__init__ (lines 59-73) and one line indented with a space before its tabs
# (line 493). The loader rewrites only those, as text, in memory (print "x" -> print("x"); the stray
# space removed), and executes the rest of the file unchanged; nothing is written to disk.
#
# A corrected variant (settings `fixes`, used only by the *_fixed models) replaces, in the same way, the
# exact text of up to three lines of the Fox and Lu system-size model (FIXES below); each must be found
# exactly once or the load fails. Without `fixes` the code runs as released.
#
# The run: one membrane of the code's Neuron class (area, noiseModel, noiseSTD as given), constant current
# I from t = 0, the code's own time step and solver (Neuron.solveStochasticModel). Spikes are counted on the
# code's voltageArray with the corpus's shared spike_times; the first interval after the first spike starts
# the count (the transient from the initial state at rest is left out), and n_isi intervals (or all within
# t_max) give the mean and CV. The noise draws come from numpy's global generator, which the code uses
# (randn, rand), seeded here before each membrane.
import os
import re
import sys
import types
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "shared"))
from spikes import interspike_intervals, spike_times  # noqa: E402

# name -> (line, text as released, replacement)
FIXES = {
    # matrix square root: U diag(sqrt(s)) V^T is a matrix product; `*` on numpy arrays is elementwise
    "sqrtm_product": (368, "S = u*sqrt(s)*v", "S = dot(u*sqrt(s),v)"),
    # K+ drift matrix, second row: the transition from state 2 to state 1 (rate 2 beta_n) is missing
    "ak_row2": (192, "(4*alphan(V), -3*alphan(V)-betan(V), 0, 0, 0),",
                "(4*alphan(V), -3*alphan(V)-betan(V), 2*betan(V), 0, 0),"),
    # K+ diffusion matrix, entry (2,2): the flux out of state 0 is 4 alpha_n x0, written with X[1]
    "dk_diag2": (203, "(4*alphan(V)*X[1]+(3*alphan(V)+ betan(V))*X[1]",
                 "(4*alphan(V)*X[0]+(3*alphan(V)+ betan(V))*X[1]"),
}

_MODS: dict = {}


def load(fixes=()):
    """The released module, executed from its file with the two Python 2 lines rewritten (and the named
    fixes applied, for a corrected variant)."""
    key = tuple(sorted(fixes))
    if key in _MODS:
        return _MODS[key]
    os.environ.setdefault("MPLBACKEND", "Agg")
    path = Path(os.environ["BOXGRAPH_SOURCE"]) / "StochasticHH_ObjectOriented.py"
    lines = []
    for line in path.read_text(encoding="latin-1").splitlines():
        line = re.sub(r'^(\s*)print\s+(".*")\s*$', r"\1print(\2)", line)
        line = re.sub(r"^ +(\t)", r"\1", line)
        lines.append(line)
    for name in key:
        ln, old, new = FIXES[name]
        if lines[ln - 1].count(old) != 1:
            raise RuntimeError(f"fix {name}: line {ln} does not hold {old!r} once")
        lines[ln - 1] = lines[ln - 1].replace(old, new)
    mod = types.ModuleType("StochasticHH_ObjectOriented")
    mod.__file__ = str(path)
    exec(compile("\n".join(lines) + "\n", str(path), "exec"), mod.__dict__)
    _MODS[key] = mod
    return mod


def simulate(I, area, noise_model, noise_std, dt, t_max, seed, fixes=()):
    """One run of the code's Neuron with constant current I (uA/cm2); returns (t, V) arrays."""
    mod = load(fixes)
    t = np.arange(0, t_max + dt / 2, dt)
    np.random.seed(int(seed))
    n = mod.Neuron(timeArray=t, inputCurrent=I * np.ones(len(t)), area=area, noiseSTD=noise_std,
                   noiseModel=noise_model)
    n.solveStochasticModel()
    return t, n.voltageArray


def isi_stats(t, v, threshold, hysteresis, n_isi):
    times = spike_times(list(t), list(v), threshold=threshold, hysteresis=hysteresis)
    isi = interspike_intervals(times)[: int(n_isi)]
    if len(isi) < 2:
        return None, None, len(isi)
    a = np.asarray(isi)
    return float(a.mean()), float(a.std(ddof=1) / a.mean()), len(isi)


def run(inputs, settings):
    s = settings
    t, v = simulate(inputs["I"], inputs["area"], s["noise_model"], inputs.get("sigma", 0.0),
                    s["dt"], s["t_max"], s["seed"], tuple(s.get("fixes", ())))
    mean, cv, _ = isi_stats(t, v, s["threshold"], s["hysteresis"], s["n_isi"])
    return {"mean_isi": mean, "cv_isi": cv}
