# Python port (our code) of the released NEURON single-compartment cells of pospischil2008: the mechanisms
# HH_traub.mod (hh2), IM_cortex.mod (im), IL_gutnick.mod (ical), IT_huguenard.mod (it), cadecay_destexhe.mod
# (cad), NEURON's built-in pas, and an IClamp, as the templates (s*_template) insert them and the demos
# (demo_*.hoc) run them. A mechanism a template does not insert is given a zero conductance; cad is on when
# gcabar_ical or gcabar_it is not zero (the templates that insert a Ca current insert cad too).
#
# What is ported, line by line:
#   HH_traub.mod  lines 67-71 (currents), 81-89 (states: m += m_exp (m_inf - m)), 92-102 (INITIAL: m = h = n = 0,
#                 tadj = 3^((celsius-36)/10)), 104-129 (rates with v2 = v - vtraub), 130-144 (vtrap, Exp).
#   IM_cortex.mod lines 58-67 (current, cnexp), 70-78 (INITIAL: m = 0, tadj = 2.3^((celsius-36)/10),
#                 tau_peak = taumax/tadj), 80-84 (m_inf, tau_m), 88-96 (exptable, a TABLE from -25 to 25 with
#                 10000 intervals, linearly interpolated as NEURON does, 0 at and beyond the ends).
#   IL_gutnick.mod lines 100-111 (carev by Nernst from cai, cao; ica = gcabar m^2 h (v - carev); cnexp). Its
#                 USEION line (59) reads eca, not cai: its cai and cao are its own PARAMETERs (lines 78-79),
#                 constant, so its carev is constant; cad's dynamic cai does not reach it.
#                 116-121 (INITIAL sets neither m nor h: both start at 0), 123-132 (rates, no singularity trap).
#   IT_huguenard.mod lines 65-75 (carev, ica = gcabar m_inf^2 h (v - carev); cnexp on h), 79-87 (INITIAL:
#                 h = 0, phi_h = q10^((celsius-24)/10)), 89-106 (m_inf, h_inf, tau_h with shift).
#   cadecay_destexhe.mod lines 56 (cai = cainf), 68-75 (cai' = drive + (cainf - cai)/taur, drive =
#                 -10000 ica/(2 F depth) clipped at 0; derivimplicit, i.e. backward Euler, exact here).
# NEURON's fixed-step scheme (secondorder = 0, as stdrun leaves it) is reproduced: at each step the currents
# are evaluated with the present states and v (IClamp at t + dt/2), v is advanced by backward Euler with the
# linearized membrane current (exact here: every current is linear in v at fixed states), and then every
# state is advanced at the new v. NEURON itself was not run (it is not installed).
#
# Units inside: v mV, t ms, conductances S/cm2, currents mA/cm2, cm uF/cm2, concentrations mM, I in nA.
import math

from spikes import interspike_intervals, spike_times

R_GAS = 8.31446261815324  # J/(mol K): NEURON's 'k-mole' (2019 SI values, nrnunits.lib)
F_NRN = 96485.33212331  # C/mol: NEURON's 'faraday' for the Nernst potential in IL and IT (not cad's 96489)


def _Exp(x):  # HH_traub.mod lines 138-144
    return 0.0 if x < -100 else math.exp(x)


def _vtrap(x, y):  # HH_traub.mod lines 130-136
    if abs(x / y) < 1e-6:
        return y * (1 - x / y / 2)
    return x / (_Exp(x / y) - 1)


_TAB_LO, _TAB_HI, _TAB_N = -25.0, 25.0, 10000


def _exptable(x):  # IM_cortex.mod lines 88-96, with NEURON's TABLE interpolation
    if x <= _TAB_LO or x >= _TAB_HI:
        return 0.0
    h = (_TAB_HI - _TAB_LO) / _TAB_N
    u = (x - _TAB_LO) / h
    i = int(u)
    f = u - i
    xi, xj = _TAB_LO + i * h, _TAB_LO + (i + 1) * h
    yi = math.exp(xi) if _TAB_LO < xi < _TAB_HI else 0.0
    yj = math.exp(xj) if _TAB_LO < xj < _TAB_HI else 0.0
    return yi + f * (yj - yi)


def hh2_rates(v, vtraub, tadj):
    """(m_inf, tau_m, h_inf, tau_h, n_inf, tau_n): HH_traub.mod lines 104-125."""
    v2 = v - vtraub
    a = 0.32 * _vtrap(13 - v2, 4)
    b = 0.28 * _vtrap(v2 - 40, 5)
    tm, mi = 1 / (a + b) / tadj, a / (a + b)
    a = 0.128 * _Exp((17 - v2) / 18)
    b = 4 / (1 + _Exp((40 - v2) / 5))
    th, hi = 1 / (a + b) / tadj, a / (a + b)
    a = 0.032 * _vtrap(15 - v2, 5)
    b = 0.5 * _Exp((10 - v2) / 40)
    tn, ni = 1 / (a + b) / tadj, a / (a + b)
    return mi, tm, hi, th, ni, tn


def im_rates(v, tau_peak):
    """(m_inf, tau_m): IM_cortex.mod lines 80-84."""
    mi = 1 / (1 + _exptable(-(v + 35) / 10))
    tm = tau_peak / (3.3 * _exptable((v + 35) / 20) + _exptable(-(v + 35) / 20))
    return mi, tm


def il_rates(v):
    """(alpha_m, beta_m, alpha_h, beta_h) at 36 degC: IL_gutnick.mod lines 123-132 (no trap at v = -27)."""
    am = 0.055 * (-27 - v) / (math.exp((-27 - v) / 3.8) - 1)
    bm = 0.94 * math.exp((-75 - v) / 17)
    ah = 0.000457 * math.exp((-13 - v) / 50)
    bh = 0.0065 / (math.exp((-15 - v) / 28) + 1)
    return am, bm, ah, bh


def it_rates(v, shift, phi_h):
    """(m_inf, h_inf, tau_h): IT_huguenard.mod lines 89-106."""
    Vm = v + shift
    mi = 1.0 / (1 + math.exp(-(Vm + 57) / 6.2))
    hi = 1.0 / (1 + math.exp((Vm + 81) / 4.0))
    th = 30.8 + (211.4 + math.exp((Vm + 113.2) / 5)) / (1 + math.exp((Vm + 84) / 3.2))
    return mi, hi, th / phi_h


def nernst_ca(cai, cao, celsius):
    """IL_gutnick.mod line 102 and IT_huguenard.mod line 67, in mV."""
    return 1e3 * (R_GAS * (celsius + 273.15)) / (2 * F_NRN) * math.log(cao / cai)


def _relax(x, xinf, dt, tau):  # cnexp for x' = (xinf - x)/tau
    return x + (1.0 - math.exp(-dt / tau)) * (xinf - x)


PARAMS = ["diam", "L", "cm", "g_pas", "e_pas", "gnabar", "gkbar", "vtraub", "ena", "ek", "q10_hh", "tref_hh",
          "gkbar_im", "taumax", "q10_im", "tref_im", "gcabar_ical", "gcabar_it", "shift", "q10_it", "tref_it",
          "cai_il", "cao_il", "cao", "cainf", "depth", "taur", "faraday", "celsius", "v_init", "I_amp", "I_dc",
          "t_del", "t_dur"]


def simulate(p, settings):
    """Trace (t, v) in ms, mV from 0 to t_del + t_dur, as the demos run it."""
    dt = float(settings.get("dt", 0.1))
    t_end = p["t_del"] + p["t_dur"] + float(settings.get("t_after", 0.0))
    area_um2 = math.pi * p["diam"] * p["L"]
    to_density = 100.0 / area_um2  # nA -> mA/cm2
    celsius = p["celsius"]
    ca_on = p["gcabar_ical"] != 0 or p["gcabar_it"] != 0
    # finitialize(v_init): v, then every INITIAL block
    v = p["v_init"]
    m = h = n = 0.0  # HH_traub.mod lines 93-95
    tadj_hh = p["q10_hh"] ** ((celsius - p["tref_hh"]) / 10)
    m_im = 0.0  # IM_cortex.mod line 72
    tau_peak = p["taumax"] / p["q10_im"] ** ((celsius - p["tref_im"]) / 10)
    mL = hL = 0.0  # IL_gutnick.mod: INITIAL sets neither, NEURON starts them at 0
    hT = 0.0  # IT_huguenard.mod line 80
    phi_h = p["q10_it"] ** ((celsius - p["tref_it"]) / 10)
    mT_inf = 0.0  # ASSIGNED, first computed at the first state update
    cai = p["cainf"]  # cadecay_destexhe.mod line 56
    ts, vs = [0.0], [v]
    nsteps = int(round(t_end / dt))
    t = 0.0
    for k in range(nsteps):
        t_mid = t + 0.5 * dt
        i_inj = p["I_dc"] + (p["I_amp"] if p["t_del"] <= t_mid < p["t_del"] + p["t_dur"] else 0.0)
        # currents with the present states (BREAKPOINT blocks)
        g_na = p["gnabar"] * m * m * m * h
        g_k = p["gkbar"] * n ** 4 + p["gkbar_im"] * m_im
        g_l = p["gcabar_ical"] * mL * mL * hL
        g_t = p["gcabar_it"] * mT_inf * mT_inf * hT
        carev_l = nernst_ca(p["cai_il"], p["cao_il"], celsius) if g_l else 0.0  # IL's own constants
        carev_t = nernst_ca(cai, p["cao"], celsius) if g_t else 0.0  # the ion's cai (cad) and cao
        G = p["g_pas"] + g_na + g_k + g_l + g_t
        E = p["g_pas"] * p["e_pas"] + g_na * p["ena"] + g_k * p["ek"] + g_l * carev_l + g_t * carev_t
        ica = g_l * (v - carev_l) + g_t * (v - carev_t)
        i_ion = G * v - E
        # backward Euler on v (cm in uF/cm2, dt in ms: cm/dt * 1e-3 is in S/cm2)
        dv = (i_inj * to_density - i_ion) / (p["cm"] * 1e-3 / dt + G)
        v = v + dv
        t = (k + 1) * dt
        # states at the new v
        mi, tm, hi, th, ni, tn = hh2_rates(v, p["vtraub"], tadj_hh)
        m = m + (1 - _Exp(-dt / tm)) * (mi - m)
        h = h + (1 - _Exp(-dt / th)) * (hi - h)
        n = n + (1 - _Exp(-dt / tn)) * (ni - n)
        if p["gkbar_im"] != 0:
            mi, tm = im_rates(v, tau_peak)
            m_im = _relax(m_im, mi, dt, tm)
        if p["gcabar_ical"] != 0:
            am, bm, ah, bh = il_rates(v)
            mL = _relax(mL, am / (am + bm), dt, 1 / (am + bm))
            hL = _relax(hL, ah / (ah + bh), dt, 1 / (ah + bh))
        if p["gcabar_it"] != 0:
            mT_inf, hi, th = it_rates(v, p["shift"], phi_h)
            hT = _relax(hT, hi, dt, th)
        if ca_on:
            drive = -10000.0 * ica / (2 * p["faraday"] * p["depth"])
            if drive <= 0.0:
                drive = 0.0
            cai = (cai + dt * (drive + p["cainf"] / p["taur"])) / (1 + dt / p["taur"])
        ts.append(t)
        vs.append(v)
    return ts, vs


def pulse_spikes(p, settings):
    """The trace and the spike times (ms) during the pulse, by the shared spikes.spike_times."""
    ts, vs = simulate(p, settings)
    times = [x for x in spike_times(ts, vs, threshold=float(settings.get("v_spike", 0.0)))
             if p["t_del"] <= x < p["t_del"] + p["t_dur"]]
    return ts, vs, times


def run(inputs, settings):
    p = {k: float(inputs[k]) for k in PARAMS}
    dt = float(settings.get("dt", 0.1))
    ts, vs, times = pulse_spikes(p, settings)
    k_del = int(round(p["t_del"] / dt))
    v_hold = vs[min(k_del, len(vs) - 1)]
    isi = interspike_intervals(times)
    f1 = 1000.0 / isi[0] if len(isi) >= 1 else 0.0
    f2 = 1000.0 / isi[1] if len(isi) >= 2 else 0.0
    return {"f1": f1, "f2": f2, "v_hold": v_hold}
