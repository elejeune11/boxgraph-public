# Phase-response curve of a single-compartment STG model neuron (Prinz, Billimoria & Marder 2003),
# Methods p. 3 ("Phase-response curves") and Results p. 12, as printed:
#   the neuron of Table 1 (same equations, integration scheme and time step as stg_neuron) receives
#   a square pulse of inhibitory synaptic conductance gsyn (Isyn = gsyn (V - Esyn), Esyn = -80 mV,
#   instantaneous on and off, gsyn = 0 before and after) lasting a fraction of the free-run burst
#   period P; phase 0 is the 1st maximum of a burst (burst onset); a pulse beginning dT after the
#   preceding onset has phase dT/P; dP is the time between the 1st burst onset after the start of
#   the pulse and the time this burst would have started without the pulse; the PRC is dP/P
#   against dT/P.
# Reader's choices (words only in the paper): the free run is the stg_neuron approach to steady
# state (500 maxima or t_transient), then the first complete period between two burst onsets is the
# reference cycle; a burst onset is a voltage maximum that follows the previous maximum by more than
# half the longest inter-maximum interval of the free run; the response is simulated from the
# state stored at the pulse start, until the first such onset after the pulse start (at most
# t_after_max). The phases are those of the curve given as input `at` (its x values).
#
# Units: conductance densities mS/cm^2, A cm^2 -> uS; gsyn nS -> uS; C nF; V mV; t ms; I nA.
import math

R = 8.314462618
F = 96485.33212


def _x(a):
    return math.exp(a) if a < 700.0 else math.inf


def params(p):
    k = 1000.0 * p["A"]
    return dict(
        gNa=p["gNa"] * k, gCaT=p["gCaT"] * k, gCaS=p["gCaS"] * k, gA=p["gA"] * k,
        gKCa=p["gKCa"] * k, gKd=p["gKd"] * k, gH=p["gH"] * k, gL=p["gleak"] * k,
        ENa=p["ENa"], EK=p["EK"], EH=p["EH"], EL=p["Eleak"], C=p["C"],
        tauCa=p["tau_Ca"], fCa=p["f"], Ca0=p["Ca0"], Ca_out=p["Ca_out"] * 1000.0,
        RT2F=R * p["T"] / (2 * F) * 1000.0)


def initial(p):
    # V, Ca, mNa, hNa, mCaT, hCaT, mCaS, hCaS, mA, hA, mKCa, mKd, mH, Vm1, Vm2 (V one and two steps back)
    return [p["V0"], p["Ca_init"], 0.0, 1.0, 0.0, 1.0, 0.0, 1.0, 0.0, 1.0, 0.0, 0.0, 0.0, p["V0"], p["V0"]]


def integrate(s, q, dt, nsteps, t0=0.0, gsyn=0.0, Esyn=-80.0, Iinj=0.0, stop=None, record=None):
    """Advance state s by up to nsteps steps of dt. Returns (state, t, maxima) where maxima are
    (t, V) of local voltage maxima found. stop(t, V, maxima) -> True ends early (checked at each
    maximum). record: a list that receives a copy of the state at every step (before the step)."""
    V, Ca, mNa, hNa, mCaT, hCaT, mCaS, hCaS, mA, hA, mKCa, mKd, mH, Vm1, Vm2 = s
    gNa, gCaT, gCaS, gA, gKCa, gKd, gH, gL = q["gNa"], q["gCaT"], q["gCaS"], q["gA"], q["gKCa"], q["gKd"], q["gH"], q["gL"]
    ENa, EK, EH, EL, C = q["ENa"], q["EK"], q["EH"], q["EL"], q["C"]
    fCa, Ca0, Ca_out, RT2F = q["fCa"], q["Ca0"], q["Ca_out"], q["RT2F"]
    eCa = math.exp(-dt / q["tauCa"])
    gs = gsyn
    exp = _x
    log = math.log
    maxima = []
    t = t0
    for n in range(nsteps):
        if record is not None:
            record.append((V, Ca, mNa, hNa, mCaT, hCaT, mCaS, hCaS, mA, hA, mKCa, mKd, mH, Vm1, Vm2))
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

        ECa = RT2F * log(Ca_out / Ca)
        g1 = gNa * mNa ** 3 * hNa
        g2 = gCaT * mCaT ** 3 * hCaT
        g3 = gCaS * mCaS ** 3 * hCaS
        g4 = gA * mA ** 3 * hA
        g5 = gKCa * mKCa ** 4
        g6 = gKd * mKd ** 4
        g7 = gH * mH
        gtot = g1 + g2 + g3 + g4 + g5 + g6 + g7 + gL + gs
        if gtot > 0:
            Vinf = (g1 * ENa + (g2 + g3) * ECa + (g4 + g5 + g6) * EK + g7 * EH + gL * EL + gs * Esyn + Iinj) / gtot
            Vn = Vinf + (V - Vinf) * math.exp(-dt * gtot / C)
        else:
            Vn = V + dt * Iinj / C
        ICa = (g2 + g3) * (Vn - ECa)
        Cainf = Ca0 - fCa * ICa
        Ca = Cainf + (Ca - Cainf) * eCa
        Vm2, Vm1, V = Vm1, V, Vn
        t = t0 + (n + 1) * dt
        if Vm1 > Vm2 and Vm1 >= V:
            maxima.append((t - dt, Vm1))
            if stop is not None and stop(t - dt, Vm1, maxima):
                break
    return [V, Ca, mNa, hNa, mCaT, hCaT, mCaS, hCaS, mA, hA, mKCa, mKd, mH, Vm1, Vm2], t, maxima


def approach(p, settings, Iinj=0.0, s=None):
    """The approach to steady state as printed (p. 4): until max_transient_maxima maxima or
    t_transient, whichever comes first."""
    q = params(p)
    dt = float(settings.get("dt", 0.05))
    n_tr = int(settings.get("max_transient_maxima", 500))
    t_tr = float(settings.get("t_transient", 10000.0))
    if s is None:
        s = initial(p)
    s, t, _ = integrate(s, q, dt, int(round(t_tr / dt)), Iinj=Iinj,
                        stop=lambda t, V, m: len(m) >= n_tr)
    return q, s, t


def reference_cycle(p, settings):
    """Free run: the reference cycle from one burst onset to the next, with the state stored at
    every step. Returns (q, record, P, thr, maxima_in_cycle) or None if no regular onsets."""
    dt = float(settings.get("dt", 0.05))
    q, s, t = approach(p, settings)
    s, t1, mx = integrate(s, q, dt, int(round(float(settings.get("t_free", 10000.0)) / dt)), t0=t)
    if len(mx) < 4:
        return None
    d = [mx[i + 1][0] - mx[i][0] for i in range(len(mx) - 1)]
    thr = 0.5 * max(d)
    onsets = [mx[i + 1][0] for i in range(len(d)) if d[i] > thr]
    if len(onsets) < 3:
        return None
    # continue to the next onset, then store one full cycle
    last = [mx[-1][0]]

    def is_onset(tt, V, m):
        prev = last[0]
        last[0] = tt
        return tt - prev > thr

    s, t2, m2 = integrate(s, q, dt, int(round(4 * (onsets[-1] - onsets[-2]) / dt)) + 10, t0=t1, stop=is_onset)
    t_on = m2[-1][0]
    # restart from the onset: the stop fired one step after the peak; step back is not possible,
    # so the cycle is stored from here (one step after the onset peak) and times are shifted by dt
    rec = []
    last[0] = t_on
    s3, t3, m3 = integrate(s, q, dt, int(round(4 * (onsets[-1] - onsets[-2]) / dt)) + 10, t0=t2, stop=is_onset,
                           record=rec)
    P = m3[-1][0] - t_on
    return q, rec, t2, t_on, P, thr, [(tt, V) for tt, V in m3]


def run(inputs, settings):
    dt = float(settings.get("dt", 0.05))
    t_after = float(settings.get("t_after_max", 400000.0))
    phases = list(inputs["at"]["x"])
    ref = reference_cycle(inputs, settings)
    if ref is None:
        return {"prc": {"x": phases, "y": [None] * len(phases)}}
    q, rec, t_rec0, t_on, P, thr, mcyc = ref
    gsyn = inputs["gsyn"] / 1000.0          # nS -> uS
    Esyn = inputs["Esyn"]
    dur = inputs["pulse_fraction"] * P
    t_next = t_on + P                       # unperturbed next onset
    ys = []
    for ph in phases:
        ts = t_on + ph * P
        k = int(round((ts - t_rec0) / dt))
        k = min(max(k, 0), len(rec) - 1)
        ts = t_rec0 + k * dt
        s = list(rec[k])
        before = [tt for tt, _ in mcyc if tt < ts] + [t_on]
        last = [max(before)]

        def is_onset(tt, V, m):
            prev = last[0]
            last[0] = tt
            return tt > ts and tt - prev > thr

        n_pulse = int(round(dur / dt))
        s, t, m = integrate(s, q, dt, n_pulse, t0=ts, gsyn=gsyn, Esyn=Esyn, stop=is_onset)
        found = m and is_onset_done(m, ts, thr, before)
        if not found:
            s, t, m2 = integrate(s, q, dt, int(round(t_after / dt)), t0=t, stop=is_onset)
            m = m + m2
            found = m and is_onset_done(m, ts, thr, before)
        if not found:
            ys.append(None)
            continue
        ys.append((m[-1][0] - t_next) / P)
    return {"prc": {"x": phases, "y": ys}}


def is_onset_done(m, ts, thr, before):
    """Whether the last maximum of m is a burst onset after ts (repeats the stop test)."""
    times = sorted(set(before + [tt for tt, _ in m]))
    tl = m[-1][0]
    i = times.index(tl)
    return tl > ts and i > 0 and tl - times[i - 1] > thr
