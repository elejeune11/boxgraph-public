# Steady firing frequency of the 2D reduced Connor-Stevens model (Methods, p. 8; Fig. 7A) under a constant
# applied current:
#   Cm dV/dt = Iapp - I_ion(V, w)       (I_ion as in reduced_cs_bifurcation: m_Na, m_A instantaneous,
#                                         m_Kd = w, h_Na and h_A evaluated at w_oo^-1(w))
#   dw/dt = (w_oo(V) - w) / tau_w(V),  tau_w = tau_w_factor * tau_mKd(V)   [tau_w is not printed]
# Start at V0 with w = w_oo(V0) (the FI protocol of the full model, Methods). Integrated with LSODA
# (rtol, atol, max_step as settings) and sampled every sample_dt ms. Spike times come from the corpus's
# shared code, spikes.spike_times, with its defaults (upward crossing of 0 mV, 10 mV hysteresis); the
# frequency is spikes.steady_rate over the spikes after t_skip with skip = 0 (setting rate_skip; the
# transient is removed by t_skip), 0 Hz if fewer than min_spikes (3) spikes after t_skip.
# Units: mV, ms, uA/cm^2; output in Hz.
import importlib.util
from pathlib import Path

from scipy.integrate import solve_ivp
from spikes import spike_times, steady_rate

_spec = importlib.util.spec_from_file_location("drion2015_reduced_for_fi", Path(__file__).parent.parent / "reduced_cs_bifurcation" / "model.py")
_red = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_red)


def times_of(p, settings):
    """The spike times of the whole trace, in ms."""
    I, C = p["Iapp"], p["Cm"]
    eps = 1e-9

    def rhs(t, y):
        V, w = y
        w = min(max(w, eps), 1 / 1.05 - eps)  # keep w inside the range of the printed inverse
        tw = p["tau_w_factor"] * _red._cs.hh(V, p)["tau_n"]
        return [(I - _red.i_ion(V, w, p)) / C, (_red.w_inf(V) - w) / tw]

    V0 = p["V0"]
    t_max = settings["t_max"]
    dt = settings.get("sample_dt", 0.01)
    n = int(round(t_max / dt))
    t_eval = [k * dt for k in range(n + 1)]
    sol = solve_ivp(rhs, (0.0, t_max), [V0, _red.w_inf(V0)], method="LSODA", t_eval=t_eval,
                    rtol=settings["rtol"], atol=settings["atol"], max_step=settings["max_step"])
    return spike_times(sol.t, sol.y[0], threshold=settings.get("spike_threshold", 0.0))


def spikes_rate(p, settings):
    """(number of spikes in the whole trace, steady rate in Hz after t_skip or None)."""
    times = times_of(p, settings)
    late = [x for x in times if x >= settings["t_skip"]]
    if len(late) < settings.get("min_spikes", 3):
        return len(times), None
    return len(times), 1000.0 * steady_rate(late, skip=settings.get("rate_skip", 0))


def run(inputs, settings):
    r = spikes_rate(inputs, settings)[1]
    return {"f": 0.0 if r is None else r}
