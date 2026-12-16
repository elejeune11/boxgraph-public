# Cornelissen et al. 2002: coronary arterial tree of 9 compartments of parallel vessel units in series
# with a constant tenth compartment (Eq. 1, Table 1), each vessel unit in wall-tension equilibrium
# (Eqs. 3-5, Fig. 2) with tone = Tone_myo x TRF_flow (Eqs. 5-7, A1-A7) or Tone_meta in the distal
# compartments, solved by the iteration of "Algorithm for Network Simulations" (p. 5).
#
# This file is the model AS PRINTED. The variants in this record import `solve` and switch on the
# corrections they declare (OPTS below), nothing else.
#
# Port units: diameters and lengths in um, pressures in mmHg, flow in ml/s, R10 in mmHg*s/ml,
# shear-stress parameters in dyn/cm^2 (and dyn/cm^2/um), NO in mol/m^3, P50 slope in mmHg/um.
# Viscosity from Eq. 2 is taken in Pa*s (the paper gives no unit).
import math

MMHG_PA = 133.322387415
PRINTED = {"viscosity": "printed", "a_p50_sign": 1.0, "tmax_factor": 1.0}


def _visc_relative(d):
    """Pries et al. (ref 35) in vivo terms of Eq. 2: eta*_0.45 and the (d/(d-1.1))^2 factor, d in um."""
    x = (d / (d - 1.1)) ** 2
    es = 6.0 * math.exp(-0.085 * d) + 3.2 - 2.44 * math.exp(-0.06 * d ** 0.645)
    return es, x


def viscosity(d, inp, opts):
    es, x = _visc_relative(d)
    if opts["viscosity"] == "printed":
        # Eq. 2 as printed: { 1 + [1.6e-3 (...) - 1] x } x
        c = inp["eta_c"]
        return (1.0 + (c * es - 1.0) * x) * x
    # corrected: eta = eta_plasma { 1 + [(...) - 1] x } x
    return inp["eta_plasma"] * (1.0 + (es - 1.0) * x) * x


def _lognormal(a, x, x0, b):
    return a * math.exp(-0.5 * (math.log(x / x0) / b) ** 2)


def unit_params(da, inp, opts):
    """Parameters of one vessel unit of anatomic diameter da (um), Eqs. A1-A7."""
    p = {}
    p["tmaxtop"] = _lognormal(inp["aT"], da, inp["x0T"], inp["bT"])  # A1
    p["HS"] = inp["O_hs"] + da * inp["S_hs"] + _lognormal(inp["a_hs"], da, inp["x0_hs"], inp["b_hs"])  # A2
    p["P50"] = inp["O_p50"] + da * inp["S_p50"] + opts["a_p50_sign"] * _lognormal(
        inp["a_p50"], da, inp["x0_p50"], inp["b_p50"])  # A3
    p["y0"] = _lognormal(inp["a_y0"], 1000.0 - da, inp["x0_y0"], inp["b_y0"])  # A4
    p["HSno"] = inp["hs_nomax"] * da ** inp["hs_hsno"] / (inp["d50"] ** inp["hs_hsno"] + da ** inp["hs_hsno"])  # A5
    p["tau50"] = inp["O_tau50"] + inp["S_tau50"] * da  # A6
    p["NOmax"] = 10.0 ** (inp["O_nomax"] + inp["a_nomax"] * math.exp(-0.5 * ((da - inp["x0_nomax"]) / inp["b_nomax"]) ** 2))  # A7
    return p


def t_pas(s):
    return 0.227 * (s - 0.705) / (1.07 - s) * s  # Eq. 3


def t_max(s, p, inp, opts):
    b, dm = inp["b"], inp["dm"]
    e0 = math.exp(-b * dm * dm)
    return opts["tmax_factor"] * p["tmaxtop"] * (math.exp(-b * (s - dm) ** 2) - e0) / (1.0 - e0)  # Eq. 4


def tone_myo(P, p):
    if P <= 0:
        return p["y0"]
    return p["y0"] + P ** p["HS"] / (p["P50"] ** p["HS"] + P ** p["HS"])  # Eq. 5


def trf_flow(tau, p, inp, A):
    t50 = p["tau50"] / A  # tau50 divided by the attenuation factor (p. 6)
    if tau <= 0 or t50 <= 0:
        no = p["NOmax"] if tau > 0 else 0.0
    else:
        no = p["NOmax"] * tau ** p["HSno"] / (t50 ** p["HSno"] + tau ** p["HSno"])  # Eq. 7
    h = inp["hs_trf"]
    if no <= 0:
        return 1.0
    return 1.0 - no ** h / (inp["no50"] ** h + no ** h)  # Eq. 6


def equilibrium(P, tone, p, inp, opts, s0):
    """Normalized diameter where T*pas + tone T*max = (P/100) d* (Fig. 2). Like the integrator of
    Fig. 2, it moves from the previous diameter s0 in the direction the tension error points and
    stops at the first equilibrium it meets."""
    f = lambda s: t_pas(s) + tone * t_max(s, p, inp, opts) - P / 100.0 * s
    lo_lim, hi_lim = 1e-4, 1.07 - 1e-9
    s0 = min(max(s0, lo_lim), hi_lim)
    f0 = f(s0)
    step = 0.005
    if f0 > 0:  # wall tension too large: diameter decreases
        a, b = s0, s0
        while True:
            a = max(b - step, lo_lim)
            if f(a) <= 0 or a == lo_lim:
                break
            b = a
        lo, hi = a, b
        if f(lo) > 0:
            return lo
    else:  # Laplace tension larger: diameter increases
        a, b = s0, s0
        while True:
            b = min(a + step, hi_lim)
            if f(b) >= 0 or b == hi_lim:
                break
            a = b
        lo, hi = a, b
    flo = f(lo)
    for _ in range(200):
        m = 0.5 * (lo + hi)
        fm = f(m)
        if (fm <= 0) == (flo <= 0):
            lo, flo = m, fm
        else:
            hi = m
        if hi - lo < 1e-13:
            break
    return 0.5 * (lo + hi)


def _curve(c):
    xs, ys = c["x"], c["y"]
    order = sorted(range(len(xs)), key=lambda k: xs[k])
    return [ys[k] for k in order]


def network(inp, settings, opts, Pp, tone_mode, A, n_meta=0, tone_meta=0.0, trf_off_proximal=False):
    """Solve the tree at perfusion pressure Pp. tone_mode: 'dilated', 'myo' or 'myo_flow'.
    The n_meta most distal compartments have tone = tone_meta when n_meta > 0. Returns the flow (ml/s),
    or nan when the tree has no physical solution (e.g. a negative total resistance)."""
    da, L, N = _curve(inp["danat"]), _curve(inp["L"]), _curve(inp["N"])
    n = len(da)
    params = [unit_params(x, inp, opts) for x in da]
    ds = [1.0] * n
    w = settings.get("relax", 0.3)
    tol = settings.get("flow_tol", 1e-10)
    Qprev = None
    for it in range(int(settings.get("max_iter", 20000))):
        d = [ds[i] * da[i] for i in range(n)]
        eta = [viscosity(x, inp, opts) for x in d]  # Pa*s
        # Eq. 1 in SI, then Pa*s/m^3 -> mmHg*s/ml
        R = [128.0 * eta[i] * L[i] * 1e-6 / (N[i] * math.pi * (d[i] * 1e-6) ** 4) / MMHG_PA * 1e-6 for i in range(n)]
        Rt = sum(R) + inp["R10"]
        if Rt == 0 or not math.isfinite(Rt):
            return float("nan")
        Q = (Pp - inp["Pout"]) / Rt  # negative when Eq. 2 as printed makes the resistances negative
        P = Pp
        new = []
        for i in range(n):
            Pm = P - Q * R[i] / 2.0
            P -= Q * R[i]
            if tone_mode == "dilated":
                tone = 0.0
            elif n_meta > 0 and i >= n - n_meta:
                tone = tone_meta
            else:
                tone = tone_myo(Pm, params[i])
                if tone_mode == "myo_flow" and not trf_off_proximal:
                    qi = Q / N[i] * 1e-6  # m^3/s
                    tau = 32.0 * qi * eta[i] / (math.pi * (d[i] * 1e-6) ** 3) * 10.0  # Pa -> dyn/cm^2 (Fig. 2)
                    tone *= trf_flow(tau, params[i], inp, A)
            new.append(equilibrium(Pm, tone, params[i], inp, opts, ds[i]))
        ds = [w * new[i] + (1.0 - w) * ds[i] for i in range(n)]
        if Qprev is not None and abs(Q - Qprev) / Q < tol and it > 3:
            return Q
        Qprev = Q
    return float("nan")


def solve(inputs, settings, opts):
    case = settings.get("case", "myo_flow")
    Pp, A = inputs["Pp"], inputs["A"]
    n_meta = int(round(inputs.get("n_meta", 0)))
    nan = float("nan")
    q_norm = network(inputs, settings, opts, inputs["P_norm"], "dilated", A)
    tone_meta = nan
    if case == "dilated":
        Q = network(inputs, settings, opts, Pp, "dilated", A)
    elif case == "myo":
        Q = network(inputs, settings, opts, Pp, "myo", A)
    elif case == "myo_flow":
        Q = network(inputs, settings, opts, Pp, "myo_flow", A)
    elif case == "meta_dilate":  # Tone_meta of the distal compartments set to zero (p. 7)
        Q = network(inputs, settings, opts, Pp, "myo_flow", A, n_meta, 0.0)
    elif case == "meta_dilate_no_block":  # and TRF_flow of the proximal compartments set to 1 (p. 8)
        Q = network(inputs, settings, opts, Pp, "myo_flow", A, n_meta, 0.0, trf_off_proximal=True)
    elif case == "meta_restore":
        # set point: myogenic tone alone; Tone_meta raised until the flow is back at it (p. 6)
        Q = network(inputs, settings, opts, Pp, "myo", A)
        f = lambda t: network(inputs, settings, opts, Pp, "myo_flow", A, n_meta, t) - Q
        lo, hi = 0.0, 1.0
        flo, fhi = f(lo), f(hi)
        if math.isnan(Q) or math.isnan(flo) or math.isnan(fhi) or (flo > 0) == (fhi > 0):
            tone_meta = nan  # no Tone_meta in [0, 1] brings the flow back to the set point
        else:
            ttol = settings.get("tone_tol", 1e-6)
            while hi - lo > ttol:
                m = 0.5 * (lo + hi)
                if (f(m) > 0) == (flo > 0):
                    lo = m
                else:
                    hi = m
            tone_meta = 0.5 * (lo + hi)
    else:
        raise ValueError(f"unknown case {case}")
    return {"Q": Q, "Qn": Q / q_norm if q_norm == q_norm and q_norm != 0 else nan, "tone_meta": tone_meta}


def run(inputs, settings):
    return solve(inputs, settings, PRINTED)
