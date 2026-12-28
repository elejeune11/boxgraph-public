# The membrane of steady_iv let go from its resting state (Fig. 15B, C): I_K of Eqs. 4 and 6, the corrected Vandenberg-Bezanilla
# I_Na, I_Cl, I_NaP and the cation current. `kick` mV off the resting potential at t = 0, then no stimulus (or one pulse).
# state: 'unstable' if V still varies by more than `amp` mV over the last third of the run, else 'stable'.
import importlib.util
from pathlib import Path

_s = importlib.util.spec_from_file_location("clay2005_siv", Path(__file__).parent.parent / "steady_iv" / "model.py")
S = importlib.util.module_from_spec(_s)
_s.loader.exec_module(S)


def run(inputs, settings):
    M = S.B.M
    m = M.Membrane(inputs, M.KNx(inputs), S.B.NaVB(inputs, False), "ghk", True, background=S.background(inputs))
    T = settings["T"]
    pulses = [(0.0, inputs["dur"], inputs["I"])] if settings["pulse"] else []
    V0, ts, vs, ks = m.run(pulses, T, settings["dt"], kick=0.0 if settings["pulse"] else settings["kick"])
    late = [v for t, v in zip(ts, vs) if t >= 2 * T / 3]
    pv = [M.refine(ts, vs, i) for i in M.spike_peaks(ts, vs)]
    pk = [p[0] for p in pv]
    n = max(len(pk), int(settings["n_out"]))     # None for a peak that does not come
    return {"state": "unstable" if max(late) - min(late) > settings["amp"] else "stable",
            "n_spikes": float(len(pk)), "V_rest": V0,
            "V_t": {"x": list(settings["t_out"]), "y": [M.at(ts, vs, t) for t in settings["t_out"]]},
            "peaks": {"x": [float(k + 1) for k in range(n)], "y": [pv[k][1] if k < len(pv) else None for k in range(n)]},
            "peak_times": {"x": [float(k + 1) for k in range(1, n)], "y": [pk[k] - pk[0] if k < len(pk) else None for k in range(1, n)]}}
