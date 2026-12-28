# The port of hodgkin_huxley_1952.cellml (cellml_membrane, loaded unchanged) run with the shock protocol
# of cellml_shock (no stimulus current; the file's initial state settles until the file's stimulus onset
# t_on, then V is displaced by dep0 at once) and read at a time t after the shock:
#   depol = V - E_R          the depolarization from the file's rest (the paper's -V)
#   gK    = g_K n^n_pow      the conductance factor of i_K (lines 373-390)
#   h                        the file's h
# The protocol and the reading at t are ours; the equations and every value are the file's.
import importlib.util
import math
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("cellml_core", Path(__file__).parent.parent / "cellml_membrane" / "model.py")
core = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(core)

BN_SIGN = 1.0


def at_time(inputs, settings, bn_sign):
    p = dict(inputs)
    t = float(p.pop("t"))
    dt = float(settings["dt"])
    s = dict(settings)
    # integrate a whole number of output steps past the shock, at least up to t
    s["t_after"] = max(1, math.ceil(t / dt - 1e-9)) * dt
    tt, y, _, t0 = core.simulate_shock(p, s, bn_sign)
    k0 = int(np.where(np.isclose(tt, t0))[0][-1])     # the shock's time appears twice: the state after it
    ts = tt[k0:] - t0
    V, _, h, n = (float(np.interp(t, ts, a[k0:])) for a in y)
    return {"depol": V - p["E_R"], "gK": p["g_K"] * n ** p["n_pow"], "h": h}


def run(inputs, settings):
    return at_time(inputs, settings, BN_SIGN)
