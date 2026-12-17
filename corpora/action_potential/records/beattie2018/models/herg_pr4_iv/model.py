"""Beattie et al. 2018: the hERG model of Eqs. 3-7 (solver in ../herg_pr3_iv/model.py) under the
inactivation protocol Pr4, summarised as the two I-V curves of Figs. E9 and E10: the peak current
during the 150 ms test step and the current at its end ("steady state"), each in absolute value and
normalised to its largest over the test voltages. The paper does not define either summary; the
choices (peak = largest |I| over the step, steady state = |I| at the step's last sample, absolute
values because the plotted curves fall to zero near E_K from both sides) are this record's
(question q_e9_e10_summary)."""
import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location(
    "beattie2018_herg_core", Path(__file__).parent.parent / "herg_pr3_iv" / "model.py")
core = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(core)


def run(inputs, settings):
    p = core.params(inputs)
    v_hold, ek = inputs["V_hold"], inputs["E_K"]
    pre_hold = settings.get("pre_hold_ms", 250.0)
    post_hold = settings.get("post_hold_ms", 200.0)
    dt = settings.get("dt_ms", 0.1)
    v_first, v_last, dv = inputs["V_first"], inputs["V_last"], inputs["V_increment"]
    vsteps = np.arange(v_first, v_last + 0.5 * dv, dv)
    x0 = core.steady_state(p, v_hold)
    x0 = core.run_steps(p, x0, [(v_hold, pre_hold), (inputs["V_leak"], inputs["t_leak"]), (v_hold, post_hold),
                                (inputs["V_pre"], inputs["t_pre"]), (inputs["V_gap"], inputs["t_gap"])])
    peak, ss = [], []
    for vs in vsteps:
        tr = core.sample(p, x0, vs, inputs["t_test"], dt)
        cur = np.abs(tr[:, 1] * (vs - ek))          # Eq. 7 with G_Kr = 1 (normalised away)
        peak.append(float(cur.max()))
        ss.append(float(cur[-1]))
    peak, ss = np.array(peak), np.array(ss)
    xs = [float(v) for v in vsteps]
    return {"I_peak": {"x": xs, "y": [float(v) for v in peak / peak.max()]},
            "I_ss": {"x": xs, "y": [float(v) for v in ss / ss.max()]}}
