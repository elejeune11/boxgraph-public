# Single-compartment STG model neuron of Prinz, Billimoria & Marder (2003), Methods (p. 2-3) and
# Table 1 (p. 2), as printed:
#   I_i = gbar_i m^p h (V - E_i) A,   tau_m dm/dt = m_inf - m,   tau_h dh/dt = h_inf - h,
#   C dV/dt = -sum_i I_i - I_input   (I_input = 0: spontaneous activity),
#   tau_Ca d[Ca]/dt = -f (I_CaT + I_CaS) - [Ca] + [Ca]_0,
#   E_Ca from the Nernst equation with [Ca]_out = 3 mM.
# Voltages in mV, times in ms (Table 1), conductance densities in mS/cm^2, A in cm^2, so that
# gbar*A is in mS and gbar*A*(V - E) in uA; we work in uS, nA, nF, ms: 1 mS = 1000 uS.
# [Ca] in uM (f is printed in uM/nA); the 3 in the IKCa m_inf is taken in the same unit.
#
# Integration as printed (p. 3): V and [Ca] with the exponential method of Dayan & Abbott (2001),
# the gating variables with the forward Euler method, time step dt (paper: 50 us).
# Initial state as printed (p. 4): V = -50 mV, [Ca] = 0.05 uM, m = 0, h = 1.
#
# Protocol (p. 4, Fig. 1): the approach to steady state is simulated until 500 voltage maxima or
# 10 s of simulated time, whichever comes first; the activity is then simulated further and
# classified from the stored local voltage extrema. The reader's simplification: instead of
# classifying after every 1-s epoch, a fixed window t_measure is simulated and classified once.
# Classification and features follow the paper's words (p. 4, 6):
#   tonic: > 10 maxima and every intermaximum interval (IMI) within 1% of the average IMI;
#   burster: a periodic sequence of k < n/2 IMIs, homologous intervals in consecutive periods
#            differing by < 1%; burst onset = 1st maximum after the longest IMI of the period;
#   spikes = maxima > 0 mV; burst duration = period minus largest interspike interval (ISI);
#   duty cycle = burst duration / period;
#   slow wave (p. 14): lowest point = lowest voltage in the period, highest point approximated by
#            the last voltage maximum in the burst, amplitude = highest - lowest;
#   area (p. 3, Fig. 2E,F): increase per discharge of T = int max[0, min(V, -15 mV) + 40 mV] dt.
import math

R = 8.314462618        # J/(mol K)
F = 96485.33212        # C/mol


def _x(a):
    """exp guarded against overflow."""
    return math.exp(a) if a < 700.0 else math.inf


def simulate(p, settings):
    dt = float(settings.get("dt", 0.05))
    t_trans = float(settings.get("t_transient", 10000.0))
    n_trans = int(settings.get("max_transient_maxima", 500))
    t_meas = float(settings.get("t_measure", 10000.0))

    A = p["A"]
    k = 1000.0 * A                                  # mS/cm^2 -> uS
    gNa, gCaT, gCaS, gA = p["gNa"] * k, p["gCaT"] * k, p["gCaS"] * k, p["gA"] * k
    gKCa, gKd, gH, gL = p["gKCa"] * k, p["gKd"] * k, p["gH"] * k, p["gleak"] * k
    ENa, EK, EH, EL = p["ENa"], p["EK"], p["EH"], p["Eleak"]
    C = p["C"]                                      # nF
    tauCa, fCa, Ca0 = p["tau_Ca"], p["f"], p["Ca0"]
    Ca_out = p["Ca_out"] * 1000.0                   # mM -> uM
    RT2F = R * p["T"] / (2 * F) * 1000.0            # mV
    exp = _x
    log = math.log

    V = p["V0"]
    Ca = p["Ca_init"]
    mNa = mCaT = mCaS = mA = mKCa = mKd = mH = 0.0
    hNa = hCaT = hCaS = hA = 1.0
    eCa = math.exp(-dt / tauCa)

    t = 0.0
    phase = 0                     # 0: approach to steady state, 1: measurement
    n_max = 0
    t_start = 0.0
    Vm2 = Vm1 = V
    Tint = 0.0
    maxima = []                   # (t, V, T) in the measurement phase
    minima = []
    t_end = t_trans
    steps = 0
    while True:
        # gating variables: forward Euler with the Table 1 functions
        mNa_i = 1 / (1 + exp((V + 25.5) / -5.29))
        hNa_i = 1 / (1 + exp((V + 48.9) / 5.18))
        tmNa = 2.64 - 2.52 / (1 + exp((V + 120) / -25))
        thNa = 1.34 / (1 + exp((V + 62.9) / -10)) * (1.5 + 1 / (1 + exp((V + 34.9) / 3.6)))
        mCaT_i = 1 / (1 + exp((V + 27.1) / -7.2))
        hCaT_i = 1 / (1 + exp((V + 32.1) / 5.5))
        tmCaT = 43.4 - 42.6 / (1 + exp((V + 68.1) / -20.5))
        thCaT = 210 - 179.6 / (1 + exp((V + 55) / -16.9))
        mCaS_i = 1 / (1 + exp((V + 33) / -8.1))
        hCaS_i = 1 / (1 + exp((V + 60) / 6.2))
        tmCaS = 2.8 + 14 / (exp((V + 27) / 10) + exp((V + 70) / -13))
        thCaS = 120 + 300 / (exp((V + 55) / 9) + exp((V + 65) / -16))
        mA_i = 1 / (1 + exp((V + 27.2) / -8.7))
        hA_i = 1 / (1 + exp((V + 56.9) / 4.9))
        tmA = 23.2 - 20.8 / (1 + exp((V + 32.9) / -15.2))
        thA = 77.2 - 58.4 / (1 + exp((V + 38.9) / -26.5))
        mKCa_i = Ca / (Ca + 3) / (1 + exp((V + 28.3) / -12.6))
        tmKCa = 180.6 - 150.2 / (1 + exp((V + 46) / -22.7))
        mKd_i = 1 / (1 + exp((V + 12.3) / -11.8))
        tmKd = 14.4 - 12.8 / (1 + exp((V + 28.3) / -19.2))
        mH_i = 1 / (1 + exp((V + 75) / 5.5))
        tmH = 2 / (exp((V + 169.7) / -11.6) + exp((V - 26.7) / 14.3))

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
        mH += dt * (mH_i - mH) / tmH

        # membrane potential: exponential method, conductances frozen over the step
        ECa = RT2F * log(Ca_out / Ca)
        g1 = gNa * mNa ** 3 * hNa
        g2 = gCaT * mCaT ** 3 * hCaT
        g3 = gCaS * mCaS ** 3 * hCaS
        g4 = gA * mA ** 3 * hA
        g5 = gKCa * mKCa ** 4
        g6 = gKd * mKd ** 4
        g7 = gH * mH
        gtot = g1 + g2 + g3 + g4 + g5 + g6 + g7 + gL
        if gtot > 0:
            Vinf = (g1 * ENa + (g2 + g3) * ECa + (g4 + g5 + g6) * EK + g7 * EH + gL * EL) / gtot
            V = Vinf + (V - Vinf) * math.exp(-dt * gtot / C)
        ICa = (g2 + g3) * (V - ECa)                 # nA
        # [Ca]: exponential method
        Cainf = Ca0 - fCa * ICa
        Ca = Cainf + (Ca - Cainf) * eCa

        steps += 1
        t = steps * dt
        # synaptic release measure T (mV ms)
        Tint += max(0.0, min(V, -15.0) + 40.0) * dt

        # local extrema at the previous step
        if Vm1 > Vm2 and Vm1 >= V:
            if phase == 0:
                n_max += 1
            else:
                maxima.append((t - dt, Vm1, Tint))
        elif Vm1 < Vm2 and Vm1 <= V and phase == 1:
            minima.append((t - dt, Vm1))
        Vm2, Vm1 = Vm1, V

        if phase == 0 and (t >= t_end - 1e-9 or n_max >= n_trans):
            phase = 1
            t_start = t
            t_end = t + t_meas
        elif phase == 1 and t >= t_end - 1e-9:
            break
    return maxima, minima, t_start, t_end, V


def features(maxima, minima, settings):
    tol = float(settings.get("periodicity_tol", 0.01))
    out = {"spike_freq": None, "area": None, "peak": None, "burst_period": None,
           "burst_duration": None, "duty_cycle": None, "spikes_per_burst": None,
           "maxima_per_period": None, "sw_low": None, "sw_high": None, "sw_amp": None,
           "regular": None, "n_maxima": float(len(maxima))}
    n = len(maxima)
    if n <= 10:
        return out
    tm = [m[0] for m in maxima]
    vm = [m[1] for m in maxima]
    Tm = [m[2] for m in maxima]
    d = [tm[i + 1] - tm[i] for i in range(n - 1)]
    mean = sum(d) / len(d)
    if all(abs(x - mean) < tol * mean for x in d):
        out["spike_freq"] = 1000.0 / mean                       # Hz
        out["area"] = (Tm[-1] - Tm[0]) / (n - 1) / 1000.0       # mV ms -> mV s per discharge
        out["peak"] = sum(vm) / n
        return out
    # bursting: smallest k < n/2 with d[i+k] within tol of d[i] for all i
    nd = len(d)
    kper = None
    for k in range(2, (n + 1) // 2):
        if all(abs(d[i + k] - d[i]) < tol * d[i] for i in range(nd - k)):
            kper = k
            break
    if kper is None:
        return _irregular_burster(out, tm, vm, d, minima, settings)
    out["regular"] = 1.0
    # the last full period: the last kper IMIs
    last = d[nd - kper:]
    jmax = max(range(kper), key=lambda j: last[j])
    # IMI index (in d) of the longest interval of the last period; burst onset follows it.
    # Take the period that starts at an onset: onset index i0 = (nd - kper + jmax) + 1 - kper
    i_gap = nd - kper + jmax
    i0 = i_gap + 1 - kper                    # onset of the last complete burst before the gap
    if i0 < 0:
        i0 += kper
        i_gap += kper
    P = tm[i0 + kper] - tm[i0]
    idx = list(range(i0, i0 + kper))         # maxima of one period, from burst onset
    spikes = [tm[i] for i in idx if vm[i] > 0]
    out["burst_period"] = P / 1000.0
    out["maxima_per_period"] = float(kper)
    out["spikes_per_burst"] = float(len(spikes))
    if spikes:
        isis = [spikes[i + 1] - spikes[i] for i in range(len(spikes) - 1)]
        isis.append(spikes[0] + P - spikes[-1])
        dur = P - max(isis)
        out["burst_duration"] = dur / 1000.0
        out["duty_cycle"] = dur / P
    t0, t1 = tm[i0], tm[i0 + kper]
    lows = [v for (t, v) in minima if t0 <= t <= t1]
    low = min(lows + [vm[i] for i in idx])
    high = vm[i0 + kper - 1]                  # last maximum before the longest IMI: end of burst
    out["sw_low"] = low
    out["sw_high"] = high
    out["sw_amp"] = high - low
    return out


def _irregular_burster(out, tm, vm, d, minima, settings):
    """The paper's less strict criterion (p. 5): bursts of maxima with the time between consecutive
    burst onsets within 10% of the average period. Burst onsets are taken (reader's choice) as the
    maxima that follow an IMI longer than half the longest IMI of the window; the features are
    averaged over the complete bursts of the window, each defined as for a regular burster."""
    tol = float(settings.get("irregular_tol", 0.10))
    gmax = max(d)
    onsets = [i + 1 for i, x in enumerate(d) if x > 0.5 * gmax]
    if len(onsets) < 3:
        return out
    periods = [tm[onsets[j + 1]] - tm[onsets[j]] for j in range(len(onsets) - 1)]
    Pm = sum(periods) / len(periods)
    if not all(abs(P - Pm) < tol * Pm for P in periods):
        return out
    rows = []
    for j in range(len(onsets) - 1):
        a, b = onsets[j], onsets[j + 1]
        P = tm[b] - tm[a]
        spikes = [tm[i] for i in range(a, b) if vm[i] > 0]
        if not spikes:
            return out
        isis = [spikes[i + 1] - spikes[i] for i in range(len(spikes) - 1)]
        isis.append(tm[b] - spikes[-1] + (spikes[0] - tm[a]))
        dur = P - max(isis)
        lows = [v for (t, v) in minima if tm[a] <= t <= tm[b]] + [vm[i] for i in range(a, b)]
        low, high = min(lows), vm[b - 1]
        rows.append((P, dur, len(spikes), b - a, low, high))
    m = len(rows)
    avg = [sum(r[i] for r in rows) / m for i in range(6)]
    out["regular"] = 0.0
    out["burst_period"] = avg[0] / 1000.0
    out["burst_duration"] = avg[1] / 1000.0
    out["duty_cycle"] = sum(r[1] / r[0] for r in rows) / m
    out["spikes_per_burst"] = avg[2]
    out["maxima_per_period"] = avg[3]
    out["sw_low"], out["sw_high"] = avg[4], avg[5]
    out["sw_amp"] = avg[5] - avg[4]
    return out


def run(inputs, settings):
    maxima, minima, _, _, _ = simulate(dict(inputs), settings)
    return features(maxima, minima, settings)
