# Prior-predictive spiking of the SBMI Hodgkin-Huxley model (Appendix A7.4, Fig. S8, Table S12).
#
# One call draws n_draws models from the model prior (a random walk on the graph of Fig. S8: S -> Il -> K;
# K -> Km weight 1, K -> Na weight 1/3; Km -> Na and Km -> CaL weight 1; CaL -> Na; Na -> Noise -> E; an
# edge into a visited node is set to zero), draws each present component's parameters from its uniform
# prior (the bounds are the inputs), simulates the printed current-balance equation
#   dV/dt = gL(EL - V) + gNa m^3 h (ENa - V) + gK n^4 (EK - V) + gM p (EK - V) + gCa q^2 r (ECa - V)
#           + Iinj + sigma eta(t)
# with Pospischil et al. (2008) kinetics (Traub-Miles Na and Kd with the threshold parameter Vt, Yamada
# I_M with tau_max = tau, Reuveni I_L), and counts the draws whose trace has at least one spike by the
# corpus's shared spikes.spike_peaks (upward crossing of v_spike = 0 mV, hysteresis 10 mV: its defaults).
# Output: the expected number of spiking models in a set of n_models prior draws (n_models x fraction).
#
# Units inside: V mV, t ms, conductances mS/cm^2 (ports are S/cm^2, x 1000), currents uA/cm^2, C uF/cm^2.
# The leading C is not printed; dV/dt is read as C dV/dt with C an input. The noise is added per step as
# dt * sigma * eta / C with eta ~ N(0, 1) drawn independently each step (the printed sigma eta(t) taken
# literally as a current). Integration: exponential Euler for gates and V, step dt (setting).
import numpy as np

from spikes import spike_peaks


def _vtrap(x, y):
    """x / (exp(x/y) - 1), elementwise, with its limit y at x = 0."""
    x = np.asarray(x, dtype=float)
    small = np.abs(x / y) < 1e-6
    safe = np.where(small, 1.0, x)
    out = safe / np.expm1(safe / y)
    return np.where(small, y * (1.0 - x / y / 2.0), out)


def _na(v, vt):
    am = 0.32 * _vtrap(-(v - vt - 13.0), 4.0)
    bm = 0.28 * _vtrap(v - vt - 40.0, 5.0)
    ah = 0.128 * np.exp(-(v - vt - 17.0) / 18.0)
    bh = 4.0 / (1.0 + np.exp(-(v - vt - 40.0) / 5.0))
    return am, bm, ah, bh


def _kd(v, vt):
    an = 0.032 * _vtrap(-(v - vt - 15.0), 5.0)
    bn = 0.5 * np.exp(-(v - vt - 10.0) / 40.0)
    return an, bn


def _km(v, tau_max):
    pinf = 1.0 / (1.0 + np.exp(-(v + 35.0) / 10.0))
    taup = tau_max / (3.3 * np.exp((v + 35.0) / 20.0) + np.exp(-(v + 35.0) / 20.0))
    return pinf, taup


def _cal(v):
    aq = 0.055 * _vtrap(-27.0 - v, 3.8)
    bq = 0.94 * np.exp((-75.0 - v) / 17.0)
    ar = 0.000457 * np.exp((-13.0 - v) / 50.0)
    br = 0.0065 / (np.exp((-15.0 - v) / 28.0) + 1.0)
    return aq, bq, ar, br


# the prior graph of Fig. S8 (edge weights from Appendix A7.4); every node but S and E is a component
EDGES = {
    "S": {"Il": 1.0},
    "Il": {"K": 1.0},
    "K": {"Km": 1.0, "Na": 1.0 / 3.0},
    "Km": {"Na": 1.0, "CaL": 1.0},
    "CaL": {"Na": 1.0},
    "Na": {"Noise": 1.0},
    "Noise": {"E": 1.0},
}


def sample_model(rng, edges=EDGES):
    """One random walk from S to E (Algorithm 1 with rule R1: edges into a visited node are set to zero)."""
    w = {a: dict(b) for a, b in edges.items()}
    seen, cur = {"S"}, "S"
    while cur != "E":
        out = {k: x for k, x in w[cur].items() if x > 0 and k not in seen}
        keys = sorted(out)
        tot = sum(out[k] for k in keys)
        nxt = keys[int(np.searchsorted(np.cumsum([out[k] / tot for k in keys]), rng.random(), side="right"))
                   if len(keys) > 1 else 0]
        seen.add(nxt)
        cur = nxt
    return seen - {"S", "E"}


def simulate(par, has_m, has_ca, inp, settings, rng):
    """Membrane potential, decimated, for a batch of models (arrays over draws)."""
    dt = float(settings["dt"])
    t_max = float(settings["t_max"])
    keep = int(settings["keep_every"])
    n = len(par["gL"])
    C = inp["C"]
    v = np.full(n, inp["V0"])
    vt = par["Vt"]
    am, bm, ah, bh = _na(v, vt)
    m, h = am / (am + bm), ah / (ah + bh)
    an, bn = _kd(v, vt)
    nn = an / (an + bn)
    pinf, _ = _km(v, par["tau"])
    p = pinf
    aq, bq, ar, br = _cal(v)
    q, r = aq / (aq + bq), ar / (ar + br)
    gL, gNa, gK = par["gL"], par["gNa"], par["gK"]
    gM = np.where(has_m, par["gM"], 0.0)
    gCa = np.where(has_ca, par["gCa"], 0.0)
    EL, ENa, EK, ECa = par["EL"], inp["ENa"], inp["EK"], inp["ECa"]
    sigma = par["sigma"]
    nsteps = int(round(t_max / dt))
    out = np.empty((nsteps // keep + 1, n), dtype=np.float32)
    out[0] = v
    t_on, t_off = inp["t_on"], inp["t_on"] + inp["t_stim"]
    for i in range(1, nsteps + 1):
        t = (i - 1) * dt
        am, bm, ah, bh = _na(v, vt)
        m = m + (am / (am + bm) - m) * -np.expm1(-dt * (am + bm))
        h = h + (ah / (ah + bh) - h) * -np.expm1(-dt * (ah + bh))
        an, bn = _kd(v, vt)
        nn = nn + (an / (an + bn) - nn) * -np.expm1(-dt * (an + bn))
        pinf, taup = _km(v, par["tau"])
        p = p + (pinf - p) * -np.expm1(-dt / taup)
        aq, bq, ar, br = _cal(v)
        q = q + (aq / (aq + bq) - q) * -np.expm1(-dt * (aq + bq))
        r = r + (ar / (ar + br) - r) * -np.expm1(-dt * (ar + br))
        gna = gNa * m ** 3 * h
        gk = gK * nn ** 4
        gm = gM * p
        gca = gCa * q * q * r
        G = gL + gna + gk + gm + gca
        I = inp["Iinj"] if t_on <= t < t_off else 0.0
        vinf = (gL * EL + gna * ENa + (gk + gm) * EK + gca * ECa + I) / G
        v = vinf + (v - vinf) * np.exp(-dt * G / C)
        v = v + dt * sigma * rng.standard_normal(n) / C
        if i % keep == 0:
            out[i // keep] = v
    return out


BOUNDS = [("gL", "gL_lo", "gL_hi", 1e3), ("EL", "EL_lo", "EL_hi", 1.0), ("gK", "gK_lo", "gK_hi", 1e3),
          ("Vt", "Vt_lo", "Vt_hi", 1.0), ("gM", "gM_lo", "gM_hi", 1e3), ("tau", "tau_lo", "tau_hi", 1.0),
          ("gNa", "gNa_lo", "gNa_hi", 1e3), ("gCa", "gCa_lo", "gCa_hi", 1e3),
          ("sigma", "sigma_lo", "sigma_hi", 1.0)]


def run(inputs, settings):
    rng = np.random.default_rng(int(settings["seed"]))
    n = int(settings["n_draws"])
    comps = [sample_model(rng) for _ in range(n)]
    has_m = np.array(["Km" in c for c in comps])
    has_ca = np.array(["CaL" in c for c in comps])
    par = {}
    for name, lo, hi, f in BOUNDS:  # S/cm^2 -> mS/cm^2 for conductances
        par[name] = rng.uniform(inputs[lo], inputs[hi], n) * f
    vs = simulate(par, has_m, has_ca, inputs, settings, rng)
    dt_keep = float(settings["dt"]) * int(settings["keep_every"])
    t = [k * dt_keep for k in range(vs.shape[0])]
    thr = float(settings["v_spike"])
    spiking = 0
    for j in range(n):
        col = vs[:, j]
        if not np.all(np.isfinite(col)) or col.max() < thr:
            continue
        if spike_peaks(t, col.tolist(), threshold=thr):
            spiking += 1
    return {"n_spiking": inputs["n_models"] * spiking / n}
