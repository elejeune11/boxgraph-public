# Single-compartment STG model neuron of Golowasch, Goldman, Abbott & Marder (2002), Methods (p. 1):
# five voltage-dependent conductances (Na, Kd, A, KCa, Ca = fast CaT + slow CaS) and a leak, with
# kinetics "exactly as described in Liu et al. (1998)", which this paper does not print.
#
# Reconstruction (the reader's): the kinetics are those Prinz, Bucher & Marder (2004, the prinz2003
# record), Table 1, print as taken "from Liu et al. (1998)", with all their time constants multiplied
# by `tau_factor`: Prinz et al. say they doubled every Liu et al. time constant, so the Liu kinetics
# are tau_factor = 0.5. No H current (this paper names none).
#   I_i = gbar_i m^p h (V - E_i) A,  tau_m dm/dt = m_inf - m,  tau_h dh/dt = h_inf - h,
#   C dV/dt = -sum_i I_i,  tau_Ca d[Ca]/dt = -f (I_CaT + I_CaS) - [Ca] + [Ca]_0,
#   E_Ca from the Nernst equation; I_KCa activation scaled by [Ca]/([Ca] + 3 uM).
# This paper (p. 1): gCaT/gCaS fixed at `ca_ratio` (printed 1.25), "values reported are for the fast
# component only", so gCaS = gCaT / ca_ratio; buffering time constant 200 ms.
# Units: mS/cm^2 * cm^2 -> uS (x1000), nA, nF, ms, mV, [Ca] in uM.
#
# Integration (the reader's choice; the paper used "a second-order accurate, stable method with
# adaptive step size"): exponential method for V and [Ca], forward Euler for the gates, step dt.
#
# Classification (the paper gives no rule; the reader's, stated here):
#   spikes: shared `spike_peaks` (upward crossing of spike_threshold, hysteresis 10 mV) in the
#     window t_measure after a transient t_transient;
#   no spike -> "silent"; one spike only -> None (cannot decide);
#   cycles: spikes are grouped into bursts at every interspike interval longer than gap_fraction
#     times the longest one; if the longest ISI is less than regular_ratio times the shortest, every
#     spike is its own cycle;
#   one spike per cycle: "one-spike burster" if the area under V between -40 and -15 mV per cycle
#     (the prinz2003 record's measure, after Goldman et al. 2001's "broad shoulder") is at least
#     the input area_limit, else "tonic spiking". Prinz et al. use 0.4 mV s with time constants
#     twice the Liu ones; with the Liu kinetics (tau_factor 0.5) every discharge is about half as
#     long, so the record adds 0.2 mV s, with alternatives;
#   n spikes in every complete burst -> the n-spike burster label (n <= 5, as in Fig. 3A);
#   otherwise "irregular".
import math

from spikes import spike_peaks

R = 8.314462618        # J/(mol K)
F = 96485.33212        # C/mol

LABELS = {1: "one-spike burster", 2: "two-spike burster", 3: "three-spike burster",
          4: "four-spike burster", 5: "five-spike burster"}
CATEGORIES = ["silent", "tonic spiking", "one-spike burster", "two-spike burster",
              "three-spike burster", "four-spike burster", "five-spike burster", "irregular"]


def _x(a):
    return math.exp(a) if a < 700.0 else math.inf


def simulate(p, settings):
    dt = float(settings.get("dt", 0.05))
    t_trans = float(settings.get("t_transient", 10000.0))
    t_meas = float(settings.get("t_measure", 5000.0))
    s = p["tau_factor"]
    k = 1000.0 * p["A"]
    gNa, gCaT, gA = p["gNa"] * k, p["gCaT"] * k, p["gA"] * k
    gCaS = gCaT / p["ca_ratio"]
    gKCa, gKd, gL = p["gKCa"] * k, p["gKd"] * k, p["gleak"] * k
    ENa, EK, EL = p["ENa"], p["EK"], p["Eleak"]
    C = p["C"]
    tauCa, fCa, Ca0 = p["tau_Ca"], p["f"], p["Ca0"]
    Ca_out = p["Ca_out"] * 1000.0
    RT2F = R * p["T"] / (2 * F) * 1000.0
    exp = _x
    log = math.log
    V = p["V0"]
    Ca = p["Ca_init"]
    mNa = mCaT = mCaS = mA = mKCa = mKd = 0.0
    hNa = hCaT = hCaS = hA = 1.0
    eCa = math.exp(-dt / tauCa)
    n_trans = int(round(t_trans / dt))
    n_tot = n_trans + int(round(t_meas / dt))
    ts, vs = [], []
    for step in range(1, n_tot + 1):
        mNa_i = 1 / (1 + exp((V + 25.5) / -5.29))
        hNa_i = 1 / (1 + exp((V + 48.9) / 5.18))
        tmNa = s * (2.64 - 2.52 / (1 + exp((V + 120) / -25)))
        thNa = s * (1.34 / (1 + exp((V + 62.9) / -10)) * (1.5 + 1 / (1 + exp((V + 34.9) / 3.6))))
        mCaT_i = 1 / (1 + exp((V + 27.1) / -7.2))
        hCaT_i = 1 / (1 + exp((V + 32.1) / 5.5))
        tmCaT = s * (43.4 - 42.6 / (1 + exp((V + 68.1) / -20.5)))
        thCaT = s * (210 - 179.6 / (1 + exp((V + 55) / -16.9)))
        mCaS_i = 1 / (1 + exp((V + 33) / -8.1))
        hCaS_i = 1 / (1 + exp((V + 60) / 6.2))
        tmCaS = s * (2.8 + 14 / (exp((V + 27) / 10) + exp((V + 70) / -13)))
        thCaS = s * (120 + 300 / (exp((V + 55) / 9) + exp((V + 65) / -16)))
        mA_i = 1 / (1 + exp((V + 27.2) / -8.7))
        hA_i = 1 / (1 + exp((V + 56.9) / 4.9))
        tmA = s * (23.2 - 20.8 / (1 + exp((V + 32.9) / -15.2)))
        thA = s * (77.2 - 58.4 / (1 + exp((V + 38.9) / -26.5)))
        mKCa_i = Ca / (Ca + 3) / (1 + exp((V + 28.3) / -12.6))
        tmKCa = s * (180.6 - 150.2 / (1 + exp((V + 46) / -22.7)))
        mKd_i = 1 / (1 + exp((V + 12.3) / -11.8))
        tmKd = s * (14.4 - 12.8 / (1 + exp((V + 28.3) / -19.2)))

        mNa += dt * (mNa_i - mNa) / tmNa
        hNa += dt * (hNa_i - hNa) / thNa
        mCaT += dt * (mCaT_i - mCaT) / tmCaT
        hCaT += dt * (hCaT_i - hCaT) / thCaT
        mCaS += dt * (mCaS_i - mCaS) / tmCaS
        hCaS += dt * (hCaS_i - hCaS) / thCaS
        mA += dt * (mA_i - mA) / tmA
        hA += dt * (hA_i - hA) / thA
        mKCa += dt * (mKCa_i - mKCa) / tmKCa
        mKd += dt * (mKd_i - mKd) / tmKd

        ECa = RT2F * log(Ca_out / Ca)
        g1 = gNa * mNa ** 3 * hNa
        g2 = gCaT * mCaT ** 3 * hCaT
        g3 = gCaS * mCaS ** 3 * hCaS
        g4 = gA * mA ** 3 * hA
        g5 = gKCa * mKCa ** 4
        g6 = gKd * mKd ** 4
        gtot = g1 + g2 + g3 + g4 + g5 + g6 + gL
        Vinf = (g1 * ENa + (g2 + g3) * ECa + (g4 + g5 + g6) * EK + gL * EL) / gtot
        V = Vinf + (V - Vinf) * math.exp(-dt * gtot / C)
        ICa = (g2 + g3) * (V - ECa)
        Cainf = Ca0 - fCa * ICa
        Ca = Cainf + (Ca - Cainf) * eCa
        if step > n_trans:
            ts.append(step * dt)
            vs.append(V)
    return ts, vs


def classify(ts, vs, settings, area_limit):
    """Label, spikes per burst and cycle period (ms) of a trace, by the rule stated at the top;
    area_limit in mV s."""
    thr = float(settings.get("spike_threshold", 0.0))
    gap_fraction = float(settings.get("gap_fraction", 0.5))
    regular_ratio = float(settings.get("regular_ratio", 1.5))
    dt = ts[1] - ts[0]
    peaks = spike_peaks(ts, vs, threshold=thr)
    if not peaks:
        return "silent", None, None
    if len(peaks) < 2:
        return None, None, None
    tp = [ts[i] for i in peaks]
    isi = [b - a for a, b in zip(tp, tp[1:])]
    if max(isi) < regular_ratio * min(isi):
        onsets = list(range(len(tp)))
    else:
        onsets = [0] + [i + 1 for i, d in enumerate(isi) if d > gap_fraction * max(isi)]
    counts = [b - a for a, b in zip(onsets, onsets[1:])]   # complete bursts only
    if len(counts) < 2:
        return None, None, None
    period = (tp[onsets[-1]] - tp[onsets[0]]) / len(counts)
    if len(set(counts)) != 1:
        return "irregular", None, period
    n = counts[0]
    if n == 1:
        i0, i1 = peaks[onsets[0]], peaks[onsets[-1]]
        area = sum(max(0.0, min(v, -15.0) + 40.0) for v in vs[i0:i1]) * dt / 1000.0 / len(counts)
        label = "one-spike burster" if area >= area_limit else "tonic spiking"
        return label, 1, period
    return LABELS.get(n, "irregular"), n, period


def run(inputs, settings):
    ts, vs = simulate(dict(inputs), settings)
    label, n, period = classify(ts, vs, settings, inputs["area_limit"])
    return {"activity": label,
            "spikes_per_burst": None if n is None else float(n),
            "period": None if period is None else period / 1000.0}
