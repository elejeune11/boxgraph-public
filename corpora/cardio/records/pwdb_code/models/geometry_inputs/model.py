"""Port (our code) of the geometric and vascular-bed inputs of one age in calculate_pwdb_input_parameters.m
(pwdb v0.1): the literature fits of proximal aortic length (lines 2075-2076) and of the four diameters
(lines 2030-2070, one linear fit per site, lines 2216-2220), the proximal-aorta length the model gets (lines
1273-1279: the fitted length scaled so that the baseline age has the geometry file's segments 1 + 2), the
diameter factor (lines 1303-1309 and 1320-1321: mean over the four sites of the percent of the baseline-age
value) and the PVC scaling factor (lines 2118-2131). The shared arithmetic is in ../pwdb_inputs/_port.py.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pwdb_inputs"))
import _port as P  # noqa: E402


def _hickson(curve, offset, span, px_span):
    return curve["x"], [offset + span * v / px_span for v in curve["y"]]


def run(inputs, settings):
    g = inputs
    age, base = g["age"], g["base_age"]
    lp1, lp2 = P.poly1(g["len_lit"]["x"], g["len_lit"]["y"])
    seg = dict(zip([int(round(x)) for x in g["geo_length"]["x"]], g["geo_length"]["y"]))
    prox_mm = 1000 * (seg[1] + seg[2])                      # line 1277: segments 1 and 2 (line 2343)
    factor = (lp1 * age + lp2) / (lp1 * base + lp2)
    sites = [_hickson(g["hick_asc"], g["hick_offset"], g["hick_span"], g["px_asc"]),
             _hickson(g["hick_desc"], g["hick_offset"], g["hick_span"], g["px_desc"]),
             _hickson(g["hick_abd"], g["hick_offset"], g["hick_span"], g["px_abd"]),
             (g["hansen"]["x"], g["hansen"]["y"])]
    fits = P.dia_fits(sites)
    lit = [p1 * age + p2 for p1, p2 in fits]
    pvc_a, pvc_b, _, _ = P.pvc_equations(g["pvc_slope"], g["pvc_intercept"], base, 1.0, 1.0)
    return {"len_lit": lp1 * age + lp2, "len_model": prox_mm * factor, "len_factor": factor,
            "dia_pct": P.dia_percent(age, fits, base),
            "dia_asc_lit": lit[0], "dia_desc_lit": lit[1], "dia_abd_lit": lit[2], "dia_car_lit": lit[3],
            "pvc": pvc_a + pvc_b * age}
