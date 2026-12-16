# The coronary tree of coronary_network, solved the same way, but returning the distributions over the
# compartments that Figs. 6-11 plot: normalized diameter, tone, Tone_myo, TRF_flow, Tone_meta, velocity,
# wall shear stress, and the changes of diameter, velocity and shear stress between two cases.
# Each call returns these at one vessel diameter d_at (um), interpolated linearly in log10(diameter)
# between the compartments of the case (or of the reference case, setting x_from: ref, as Figs. 10 and
# 11C plot changes against the control diameter). Variants set OPTS.
import importlib.util
import math
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "cornelissen2002_coronary_network", Path(__file__).resolve().parent.parent / "coronary_network" / "model.py")
_net = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_net)

OPTS = _net.PRINTED
NAN = float("nan")


def state(inp, settings, opts, Pp, tone_mode, A, n_meta=0, tone_meta=0.0, trf_off_proximal=False):
    """The converged tree as lists per compartment (largest first), as _net.network solves it."""
    da, L, N = _net._curve(inp["danat"]), _net._curve(inp["L"]), _net._curve(inp["N"])
    n = len(da)
    params = [_net.unit_params(x, inp, opts) for x in da]
    ds = [1.0] * n
    w = settings.get("relax", 0.3)
    tol = settings.get("flow_tol", 1e-10)
    Qprev = None
    for it in range(int(settings.get("max_iter", 20000))):
        d = [ds[i] * da[i] for i in range(n)]
        eta = [_net.viscosity(x, inp, opts) for x in d]
        R = [128.0 * eta[i] * L[i] * 1e-6 / (N[i] * math.pi * (d[i] * 1e-6) ** 4) / _net.MMHG_PA * 1e-6 for i in range(n)]
        Rt = sum(R) + inp["R10"]
        if Rt == 0 or not math.isfinite(Rt):
            return None
        Q = (Pp - inp["Pout"]) / Rt
        P = Pp
        new, rec = [], []
        for i in range(n):
            Pm = P - Q * R[i] / 2.0
            P -= Q * R[i]
            qi = Q / N[i] * 1e-6  # m^3/s
            tau = 32.0 * qi * eta[i] / (math.pi * (d[i] * 1e-6) ** 3) * 10.0  # dyn/cm^2 (Fig. 2)
            tm, trf, tmeta = NAN, NAN, NAN
            if tone_mode == "dilated":
                tone = 0.0
            elif n_meta > 0 and i >= n - n_meta:
                tone = tmeta = tone_meta
            else:
                tm = _net.tone_myo(Pm, params[i])
                trf = 1.0
                if tone_mode == "myo_flow" and not trf_off_proximal:
                    trf = _net.trf_flow(tau, params[i], inp, A)
                tone = tm * trf
            v = qi / (math.pi * (d[i] * 1e-6) ** 2 / 4.0) * 1e3  # mm/s
            rec.append({"d": d[i], "dstar": ds[i], "tone": tone, "tone_myo": tm, "trf": trf, "tone_meta": tmeta,
                        "v": v, "tau": tau})
            new.append(_net.equilibrium(Pm, tone, params[i], inp, opts, ds[i]))
        ds = [w * new[i] + (1.0 - w) * ds[i] for i in range(n)]
        if Qprev is not None and abs(Q - Qprev) / Q < tol and it > 3:
            return {"Q": Q, "units": rec}
        Qprev = Q
    return None


_SOLVED = {}  # memo: a sweep calls the model once per d_at with the same tree; the tree is solved once


def solve_case(inp, settings, opts, case):
    key = (case, repr(sorted((k, v) for k, v in inp.items() if k != "d_at")),
           repr(sorted(settings.items())), repr(sorted(opts.items())))
    if key not in _SOLVED:
        _SOLVED[key] = _solve_case(inp, settings, opts, case)
    return _SOLVED[key]


def _solve_case(inp, settings, opts, case):
    Pp, A = inp["Pp"], inp["A"]
    n_meta = int(round(inp.get("n_meta", 0)))
    if case in ("dilated", "myo", "myo_flow"):
        return state(inp, settings, opts, Pp, case, A)
    if case == "meta_dilate":
        return state(inp, settings, opts, Pp, "myo_flow", A, n_meta, 0.0)
    if case == "meta_dilate_no_block":
        return state(inp, settings, opts, Pp, "myo_flow", A, n_meta, 0.0, trf_off_proximal=True)
    if case == "meta_control":
        # Tone_meta raised until the flow is back at the set point of myogenic tone alone (p. 6)
        q_set = _net.network(inp, settings, opts, Pp, "myo", A)
        f = lambda t: _net.network(inp, settings, opts, Pp, "myo_flow", A, n_meta, t) - q_set
        lo, hi = 0.0, 1.0
        flo, fhi = f(lo), f(hi)
        if any(math.isnan(x) for x in (q_set, flo, fhi)) or (flo > 0) == (fhi > 0):
            return None
        while hi - lo > settings.get("tone_tol", 1e-6):
            m = 0.5 * (lo + hi)
            if (f(m) > 0) == (flo > 0):
                lo = m
            else:
                hi = m
        return state(inp, settings, opts, Pp, "myo_flow", A, n_meta, 0.5 * (lo + hi))
    raise ValueError(f"unknown case {case}")


def _interp(xs, ys, x, slack=0.05):
    """Linear in log10(x) between the points, extrapolated at most `slack` decades beyond them."""
    pts = sorted((math.log10(a), b) for a, b in zip(xs, ys) if a > 0 and b == b)
    if not pts or x <= 0:
        return NAN
    u = math.log10(x)
    if u < pts[0][0] - slack or u > pts[-1][0] + slack:
        return NAN
    if len(pts) == 1:
        return pts[0][1]
    k = 0
    while k < len(pts) - 2 and u > pts[k + 1][0]:
        k += 1
    (u0, y0), (u1, y1) = pts[k], pts[k + 1]
    return y0 + (y1 - y0) * (u - u0) / (u1 - u0) if u1 != u0 else y0


KEYS = ["dstar", "tone", "tone_myo", "trf", "tone_meta", "v", "tau"]


def profiles(inputs, settings, opts):
    out = {k: NAN for k in KEYS + ["dd", "dv", "dtau", "Q"]}
    s = solve_case(inputs, settings, opts, settings.get("case", "myo_flow"))
    if s is None:
        return out
    ref = None
    if settings.get("ref_case"):
        ref = solve_case(inputs, settings, opts, settings["ref_case"])
    use_ref_x = settings.get("x_from", "case") == "ref" and ref is not None
    xs = [u["d"] for u in (ref if use_ref_x else s)["units"]]
    x = inputs["d_at"]
    for k in KEYS:
        out[k] = _interp(xs, [u[k] for u in s["units"]], x)
    if ref is not None:
        for k, src in (("dd", "d"), ("dv", "v"), ("dtau", "tau")):
            ch = [100.0 * (a[src] / b[src] - 1.0) for a, b in zip(s["units"], ref["units"])]
            out[k] = _interp(xs, ch, x)
    out["Q"] = s["Q"]
    return out


def run(inputs, settings):
    return profiles(inputs, settings, OPTS)
