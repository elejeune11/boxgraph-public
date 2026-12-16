# GLIF4 (LIF with reset rules and two after-spike currents): main Eqs. 1-3, 5-7; SI Eqs. 7-10.
# Forward Euler at the paper's step. Port units: I_e, dI1, dI2 pA; R Mohm; C pF;
# EL, theta_inf, dV, dTheta_s mV; delta_t ms; k1, k2, b_s 1/s. Internally time is in ms.
# The same integrator serves all five levels (glif1 ... glif5); only LEVEL differs.
# The rate is the corpus's shared spikes.firing_rate (count over [0, t_max) / duration). Spikes are the
# model's own threshold events (a hybrid model has no upstroke for spikes.spike_times to detect).

from spikes import firing_rate

LEVEL = 4


def _simulate(p, s, level):
    dt = float(s.get("dt", 0.2))
    t_max = float(s.get("t_max", 1000.0))
    I = p["I_e"]
    R = p["R"]
    C = p["C"]
    EL = p["EL"]
    th_inf = p["theta_inf"]
    cut = p["delta_t"]
    asc = level in (3, 4, 5)
    rules = level in (2, 4, 5)
    vth = level == 5
    dI = (p["dI1"], p["dI2"]) if asc else (0.0, 0.0)
    k = (p["k1"] / 1000.0, p["k2"] / 1000.0) if asc else (0.0, 0.0)
    fv = p["fv"] if rules else 0.0
    dV = p["dV"] if rules else 0.0
    dths = p["dTheta_s"] if rules else 0.0
    bs = p["b_s"] / 1000.0 if rules else 0.0
    av = p["a_v"] / 1000.0 if vth else 0.0
    bv = p["b_v"] / 1000.0 if vth else 0.0
    Vr = p.get("V_r", EL)

    V = EL
    I1 = I2 = 0.0
    ths = thv = 0.0
    t = 0.0
    spikes = []
    while t < t_max:
        if V > th_inf + ths + thv:
            spikes.append(t)
            # after the refractory period delta_t the state is updated from the pre-spike state
            if rules:
                V = EL + fv * (V - EL) - dV          # Eq. 5 as printed
                ths = ths + dths                     # Eq. 6
            else:
                V = Vr                               # SI Eqs. 2 and 6
            I1 = 1.0 * I1 + dI[0]                    # Eq. 7, f_j = 1 as the main text states
            I2 = 1.0 * I2 + dI[1]
            # Eq. 8: Theta_v unchanged
            t += cut
            continue
        dVdt = (I + I1 + I2 - 1000.0 * (V - EL) / R) / C   # Eq. 1
        dthv = av * (V - EL) - bv * thv                     # Eq. 4
        V += dt * dVdt
        I1 += -dt * k[0] * I1                               # Eq. 3
        I2 += -dt * k[1] * I2
        ths += -dt * bs * ths                               # Eq. 2
        thv += dt * dthv
        t += dt
    n = len(spikes)
    return {
        "n_spikes": float(n),
        "t_first": spikes[0] if n else None,
        "rate": 1000.0 * firing_rate(spikes, 0.0, t_max),   # shared definition; spikes in ms -> Hz
    }


def run(inputs, settings):
    return _simulate(inputs, settings, LEVEL)
