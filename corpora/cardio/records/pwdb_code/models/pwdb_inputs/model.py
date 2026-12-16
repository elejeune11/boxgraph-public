"""Port (our code) of the age equations calculate_pwdb_input_parameters.m (pwdb v0.1) derives from its
literature data, the coefficients the paper prints in Table A2 and Eq. 1:
  SV mean and SD           lines 1988-1997, fitted linearly (lines 2216-2220)
  HR SD                    lines 2008-2025 (pooled SD of three Petersen groups)
  MAP SD                   line 2153, fitted linearly (line 2227)
  proximal aortic length   lines 2075-2081, fitted linearly, as percent of the fit at the baseline age
                           (the scaling of lines 1277-1279)
  large-artery diameter    lines 2030-2070 fitted per site, then lines 1303-1317: mean percent change of the
                           four sites at the database ages; its line (the fitlm of comment line 1312) and the
                           SD as a fixed fraction of the mean (Agmon, line 1315)
  PVC                      lines 2118-2131, as percent of the baseline-age value
  LVET SD                  line 1361
  Eq. 1                    lines 1349-1352: fitlm 'lvet ~ 1 + hr + sv' on the Weissler data
The shared arithmetic is in _port.py.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _port as P  # noqa: E402


def _hickson(curve, offset, span, px_span):
    return curve["x"], [offset + span * v / px_span for v in curve["y"]]


def run(inputs, settings):
    g = inputs
    out = {}
    out["sv_a"], out["sv_b"], out["sv_c"], out["sv_d"] = P.sv_equations(
        g["su_a"], g["su_b"], g["sl_a"], g["sl_b"], g["age_lo"], g["age_hi"], g["q_lo"], g["q_hi"])
    out["hr_sd"] = P.hr_sd_pooled(g["pet_mean"]["y"], g["pet_sd"]["y"], g["pet_n"]["y"])
    out["map_sd_d"], out["map_sd_c"] = P.poly1(g["map_sd_lit"]["x"], g["map_sd_lit"]["y"])
    base = g["base_age"]
    lp1, lp2, ls1, ls2 = P.len_fits(g["len_lit"]["x"], g["len_lit"]["y"],
                                    g["bens_sd"]["y"][0] / g["bens_mean"]["y"][0],
                                    g["bens_sd"]["y"][1] / g["bens_mean"]["y"][1])
    f0 = lp1 * base + lp2
    out["len_a"], out["len_b"] = 100 * lp2 / f0, 100 * lp1 / f0
    out["len_c"], out["len_d"] = 100 * ls2 / f0, 100 * ls1 / f0
    sites = [_hickson(g["hick_asc"], g["hick_offset"], g["hick_span"], g["px_asc"]),
             _hickson(g["hick_desc"], g["hick_offset"], g["hick_span"], g["px_desc"]),
             _hickson(g["hick_abd"], g["hick_offset"], g["hick_span"], g["px_abd"]),
             (g["hansen"]["x"], g["hansen"]["y"])]
    fits = P.dia_fits(sites)
    ages = g["design_ages"]["x"]
    pct = [P.dia_percent(a, fits, base) for a in ages]
    out["dia_b"], out["dia_a"] = P.poly1(ages, pct)
    r = float(np.mean([s / m for s, m in zip(g["agmon_sd"]["y"], g["agmon_mean"]["y"])]))
    out["dia_c"], out["dia_d"] = r * out["dia_a"], r * out["dia_b"]
    a, b, c, d = P.pvc_equations(g["pvc_slope"], g["pvc_intercept"], base, g["pvc_sd_num"], g["pvc_sd_den"])
    out["pvc_a"], out["pvc_b"], out["pvc_c"], out["pvc_d"] = 100 * a, 100 * b, 100 * c, 100 * d
    out["lvet_sd"] = g["lvet_mean"] * g["g_sd"] / g["g_mean"]
    X = np.column_stack([np.ones(len(g["w_hr"]["y"])), g["w_hr"]["y"], g["w_sv"]["y"]])
    beta = np.linalg.lstsq(X, 1000 * np.asarray(g["w_lvet"]["y"]), rcond=None)[0]
    out["eq1_b0"], out["eq1_bhr"], out["eq1_bsv"] = (float(x) for x in beta)
    return {k: float(v) for k, v in out.items()}
