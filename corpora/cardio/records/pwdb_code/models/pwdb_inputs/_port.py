"""Our Python port of parts of pwdb_v0.1/calculate_pwdb_input_parameters.m (pwdb release v.0.1.1).

Not the authors' code: a restatement, line by line, of the arithmetic of the MATLAB functions named
below. Every number comes in as an input (the values written in the MATLAB, entered in data.yaml);
the only constants here are the MATLAB functions' own (norminv, fit 'poly1', interp1 'pchip',
fitlm/predict, fminsearch), restated with numpy/scipy.
"""
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.optimize import brentq
from scipy.stats import norm, t as student_t


def poly1(x, y):
    """MATLAB fit(x, y, 'poly1'): least squares y = p1 x + p2."""
    p1, p2 = np.polyfit(np.asarray(x, float), np.asarray(y, float), 1)
    return float(p1), float(p2)


def pchip_extrap(x, y, xq):
    """MATLAB interp1(x, y, xq, 'pchip', 'extrap')."""
    return PchipInterpolator(np.asarray(x, float), np.asarray(y, float), extrapolate=True)(xq)


# ------------------------------------------------------------------ lines 1988-1997: 'sv'
def sv_equations(su_a, su_b, sl_a, sl_b, age_lo, age_hi, ref_lo, ref_hi):
    age = np.arange(age_lo, age_hi + 1)
    sv_u = su_a + su_b * age          # line 1992 (su_b printed negative)
    sv_l = sl_a + sl_b * age          # line 1993
    v = (sv_u + sv_l) / 2             # line 1994
    z = norm.ppf(ref_hi) - norm.ppf(ref_lo)   # range(norminv([0.05,0.95]))
    sd = (sv_u - sv_l) / z            # line 1997
    b, a = poly1(age, v)              # lines 2216, 2219 ('decrease': linear fits)
    d, c = poly1(age, sd)
    return a, b, c, d


# ------------------------------------------------------------------ lines 2002-2025: 'hr'
def hr_mean(age, yashin_age, yashin_px, hr_lo, hr_span, px_lo, px_hi):
    v = hr_lo + (hr_span * (np.asarray(yashin_px, float) - px_lo) / (px_hi - px_lo))   # line 2004
    return float(pchip_extrap(yashin_age, v, age))    # line 2225 ('complex')


def hr_sd_pooled(means, sds, ns):
    means, sds, ns = (np.asarray(a, float) for a in (means, sds, ns))
    overall_n = ns.sum()
    overall_mean = (means * ns).sum() / overall_n
    s2 = 0.0
    for m, s, n in zip(means, sds, ns):                     # lines 2012-2020
        c = (s ** 2) * (n - 1) + n * m ** 2 + n * overall_mean ** 2 - 2 * n * m * overall_mean
        s2 += c / (overall_n - 1)
    return float(np.sqrt(s2))


# ------------------------------------------------------------------ lines 2072-2081: 'len'
def len_fits(age_pts, len_pts, sd_ratio_1, sd_ratio_2):
    p1, p2 = poly1(age_pts, len_pts)
    r = np.mean([sd_ratio_1, sd_ratio_2])
    s1, s2 = poly1(age_pts, r * np.asarray(len_pts, float))
    return p1, p2, s1, s2


# ------------------------------------------------------------------ lines 2027-2070, 1303-1317: 'dia'
def dia_fits(sites):
    """sites: list of (age_pts, dia_pts) for asc, desc thor, abd aorta, carotid; each fitted by poly1."""
    return [poly1(a, d) for a, d in sites]


def dia_percent(age, fits, base_age):
    """Mean over the four sites of 100 * D_site(age) / D_site(base_age) (lines 1304-1309)."""
    return float(np.mean([100 * (p1 * age + p2) / (p1 * base_age + p2) for p1, p2 in fits]))


# ------------------------------------------------------------------ lines 2115-2131: 'pvc'
def pvc_equations(slope, intercept, base_age, sd_num, sd_den):
    scale = 1 / (slope * base_age + intercept)       # line 2128
    a, b = intercept * scale, slope * scale          # scaling factor (1 at 25 yr)
    r = sd_num / sd_den                              # line 2125
    return a, b, r * a, r * b


# ------------------------------------------------------------------ lines 1348-1382: 'lvet'
def lvet_regression(hr_pts, sv_pts, lvet_pts):
    """fitlm(tbl, 'lvet ~ 1 + hr + sv'): returns a function giving (prediction, 1-SD half width) as
    predict(mdl, X, 'Alpha', 0.3173) does by default (confidence interval of the fitted curve)."""
    X = np.column_stack([np.ones(len(hr_pts)), hr_pts, sv_pts]).astype(float)
    y = np.asarray(lvet_pts, float)
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    dfe = len(y) - X.shape[1]
    s2 = float(((y - X @ beta) ** 2).sum() / dfe)
    cov = s2 * np.linalg.inv(X.T @ X)

    def predict(hr, sv, alpha):
        x = np.column_stack([np.ones(np.size(hr)), np.ravel(hr), np.ravel(sv)])
        yhat = x @ beta
        se = np.sqrt(np.einsum("ij,jk,ik->i", x, cov, x))
        return yhat, student_t.ppf(1 - alpha / 2, dfe) * se
    return predict


def lvet_design(predict, alpha, hr0, hr_sd, sv0, sv_sd, mean_target, sd_target, n_other):
    """LVET of every subject at one age in the 3-level design (lines 1353-1379). Only HR, SV and the
    LVET level enter LVET; each of their 27 combinations occurs 3^n_other times (the other varied
    properties). Returns a dict (hr_level, sv_level, lvet_level) -> LVET, and the SD over all subjects."""
    levels = [-1.0, 0.0, 1.0]
    keys = [(h, s, l) for h in levels for s in levels for l in levels]
    hr = np.array([hr0 + h * hr_sd for h, _, _ in keys])
    sv = np.array([sv0 + s * sv_sd for _, s, _ in keys])
    val, sd = predict(hr, sv, alpha)
    raw = val + np.array([l for _, _, l in keys]) * sd                     # line 1357
    w = 3 ** n_other
    allv = np.repeat(raw, w)                                               # every subject at this age
    norm1 = mean_target * allv / allv.mean()                               # line 1371
    m = norm1.mean()
    norm2 = m + sd_target * (norm1 - m) / norm1.std(ddof=1)                # line 1373
    per_key = norm2[::w]
    return dict(zip(keys, per_key)), float(norm2.std(ddof=1))


# ------------------------------------------------------------------ lines 1384-1389: 'pvr'
def pvr(hr, sv, mbp, p_out_mmHg, p_drop, mmHg):
    mean_flow = hr * sv / 1000 / (1000 * 60)
    network_r = (mmHg * p_drop) / mean_flow
    return ((mmHg * mbp) - p_out_mmHg * mmHg) / mean_flow - network_r


# ------------------------------------------------------------------ lines 1396-1497: desired cf PWV
def desired_cf_pwv(age, mbp, A, B, C, sbp, dbp, map_frac, n_lo=5, n_hi=3, age_lo=20, age_hi=80):
    A, B, C, sbp, dbp = (list(map(float, v)) for v in (A, B, C, sbp, dbp))

    def extrap(vals, xs, xq):   # interp1(xs, vals, xq, 'linear', 'extrap')
        xs = np.asarray(xs, float)
        vals = np.asarray(vals, float)
        out = []
        for q in xq:
            if q <= xs[0]:
                i = 0
            elif q >= xs[-1]:
                i = len(xs) - 2
            else:
                i = int(np.searchsorted(xs, q)) - 1
            out.append(vals[i] + (vals[i + 1] - vals[i]) * (q - xs[i]) / (xs[i + 1] - xs[i]))
        return out
    lo = list(range(1 - n_lo, 1))                # lines 1408-1420: five below
    sbp2 = extrap(sbp[:3], [1, 2, 3], lo) + sbp
    dbp2 = extrap(dbp[:3], [1, 2, 3], lo) + dbp
    A2 = extrap(A[:3], [1, 2, 3], lo) + A
    B2 = extrap(B[:3], [1, 2, 3], lo) + B
    C2 = extrap(C[:3], [1, 2, 3], lo) + C
    hi = [2 + k for k in range(1, n_hi + 1)]     # lines 1423-1435: three above
    sbp2 += extrap(sbp2[-2:], [1, 2], hi)
    dbp2 += extrap(dbp2[-2:], [1, 2], hi)
    A2 += extrap(A2[-2:], [1, 2], hi)
    B2 += extrap(B2[-2:], [1, 2], hi)
    C2 += extrap(C2[-2:], [1, 2], hi)
    mbps = np.array(dbp2) + map_frac * (np.array(sbp2) - np.array(dbp2))   # line 1438
    inds = np.arange(1, len(mbps) + 1)
    ages = np.arange(age_lo, age_hi + 1)                                    # line 1466
    a = ages[np.argmin(np.abs(ages - age))]
    pwv = np.array(A2) * a + np.array(B2) * a ** 2 + np.array(C2)           # line 1468
    ind = extrap(inds, mbps, [mbp])[0]                                      # line 1488
    ind = min(max(ind, 1), len(mbps))
    return float(np.interp(ind, inds, pwv))                                 # line 1497


# ------------------------------------------------------------------ lines 1891-1945: wave speeds
def empirical_wave_speed(r_cm, k, rho):
    eh_d0 = k[0] * np.exp(k[1] * r_cm) + k[2]
    return np.sqrt((2 / 3) * (eh_d0 / (rho / 1000))) / 100


def aortic_pwv(net, k, rho):
    L, ri, ro = net["length"], net["inlet_radius"], net["outlet_radius"]
    ws = empirical_wave_speed(100 * (ri + ro) / 2, k, rho)
    s = lambda idx: [i - 1 for i in idx]   # MATLAB 1-based segment numbers
    car = s([1, 2])
    lc = list(L[car]) + [L[14] / 2]
    rc = 100 * (ri[14] - 0.25 * (ri[14] - ro[14]))
    vc = list(ws[car]) + [empirical_wave_speed(rc, k, rho)]
    fem = s([1, 2, 14, 18, 27, 28, 35, 37, 39, 41, 42, 44])
    lf = list(L[fem]) + [L[45] / 2]
    rf = 100 * (ri[45] - 0.25 * (ri[45] - ro[45]))
    vf = list(ws[fem]) + [empirical_wave_speed(rf, k, rho)]
    path = sum(lf) - sum(lc)
    tt = sum(np.array(lf) / np.array(vf)) - sum(np.array(lc) / np.array(vc))
    return path / tt


def scaled_network(geo, len_factor, dia_factor, radius_threshold):
    """Lines 1277-1290 (proximal aorta = segments 1 and 2) and 1324-1338 (diameters)."""
    net = {k: np.array(v, float) for k, v in geo.items()}
    prox = [0, 1]
    net["length"][prox] = net["length"][prox] * len_factor
    av = (net["inlet_radius"] + net["outlet_radius"]) / 2
    segs = av >= radius_threshold
    out_nodes = set(net["outlet_node"][segs].tolist())
    extra = np.array([n in out_nodes for n in net["inlet_node"]])
    inlets = segs | extra
    net["inlet_radius"][inlets] *= dia_factor
    net["outlet_radius"][segs] *= dia_factor
    return net


def optimal_k3(net, k1, k2, k3_start, rho, target):
    """fminsearch of |PWV_aorta(k3) - target| from k3_start (lines 1548-1551); the aortic PWV rises
    monotonically with k3, so the minimum is the root, found here by bracketing."""
    f = lambda k3: aortic_pwv(net, (k1, k2, k3), rho) - target
    lo, hi = k3_start / 4, k3_start * 4
    while f(lo) > 0:
        lo /= 2
    while f(hi) < 0:
        hi *= 2
    return brentq(f, lo, hi, xtol=1e-6, rtol=1e-12)
