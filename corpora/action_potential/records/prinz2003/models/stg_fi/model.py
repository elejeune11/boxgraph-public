# Steady-state discharge frequency of an STG model neuron under a DC current step (Prinz, Billimoria &
# Marder 2003, p. 10-12, Fig. 7F), as stated in words:
#   the spontaneous activity is simulated to steady state (stg_neuron protocol: 500 maxima or
#   t_transient); the input current is then stepped from 0 to I and the simulation continued until a
#   new steady state is reached; the steady-state activity under I is characterized.
# Reader's choices (the paper does not define them): the new steady state is the same approach rule
# (500 maxima or t_transient) applied after the step; the steady-state frequency is the number of
# voltage maxima (whatever their peak) per second in the following t_measure window, which is 1/IMI
# for a tonic neuron, maxima per second for a burster, and 0 for a silent neuron. The step time
# (halfway through the largest IMI) is not reproduced: it cannot change a steady state.
# Uses the integrator of stg_prc (same equations, Table 1, exponential/Euler scheme, dt).
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("_stg_prc_core", os.path.join(_here, "..", "stg_prc", "model.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)


def run(inputs, settings):
    dt = float(settings.get("dt", 0.05))
    t_meas = float(settings.get("t_measure", 10000.0))
    I = float(inputs["I"])
    q, s, t = P.approach(inputs, settings)                 # spontaneous steady state at 0 nA
    if I != 0.0:
        q, s, t = P.approach(inputs, settings, Iinj=I, s=s)  # new steady state under I
    rec = []
    P.integrate(s, q, dt, int(round(t_meas / dt)), t0=t, Iinj=I, record=rec)
    return {"freq": 1000.0 * count_maxima([r[0] for r in rec], float(settings.get("min_rise", 1e-6))) / t_meas}


def count_maxima(v, min_rise):
    """Local maxima of v that rise more than min_rise (mV) above the preceding local minimum
    (reader's numerical choice: excludes ripple at the level of the integration's round-off at a
    fixed point, keeps any oscillation larger than that, however small)."""
    n = 0
    low = v[0]
    for i in range(1, len(v) - 1):
        if v[i] < v[i - 1] and v[i] <= v[i + 1]:
            low = v[i]
        elif v[i] > v[i - 1] and v[i] >= v[i + 1]:
            if v[i] - low > min_rise:
                n += 1
            low = v[i]
    return n
