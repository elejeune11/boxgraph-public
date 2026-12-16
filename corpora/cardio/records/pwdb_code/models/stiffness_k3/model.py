"""Port (our code) of the arterial stiffness of the baseline subject of one age in
calculate_pwdb_input_parameters.m (pwdb v0.1):
  geometry     lines 1264-1290 (proximal aorta = segments 1, 2 scaled by the length factor) and 1324-1338
               (every segment of mean radius >= 0.003462 sqrt(1.5) m, and the inlets joined to their ends,
               scaled by the diameter factor)
  target       lines 1396-1497: Mattace-Raso PWV = A age + B age^2 + C per BP category, extended by linear
               extrapolation (five categories below, three above), MAP of each category = DBP + 0.4 (SBP - DBP),
               the subject's MAP placed among them by linear interpolation of the category index
  k3           lines 1524-1557 and 1891-1957: k1 = 3e6, k2 = -9 x 1.5, k3 chosen so that the theoretical
               carotid-femoral wave speed (segment wave speeds c0^2 = (2/3)(k1 exp(k2 r) + k3)/rho, r the mean of
               inlet and outlet radius in cm; path aorta-femoral midpoint minus aorta-carotid midpoint) equals
               the target. The code uses fminsearch on |difference| from k3 = 3.37e5; here the root is bracketed.
MAP, length factor and diameter percent are taken from curves over age at this age.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pwdb_inputs"))
import _port as P  # noqa: E402


def _at(curve, x):
    for xi, yi in zip(curve["x"], curve["y"]):
        if abs(xi - x) < 1e-9:
            return yi
    raise ValueError(f"no value at {x}")


def _by_segment(curve):
    pairs = sorted(zip([int(round(x)) for x in curve["x"]], curve["y"]))
    return [v for _, v in pairs]


def run(inputs, settings):
    g = inputs
    age = g["age"]
    mbp, lf, dp = _at(g["mbp"], age), _at(g["len_factor"], age), _at(g["dia_pct"], age)
    geo = {"inlet_node": _by_segment(g["geo_inlet_node"]), "outlet_node": _by_segment(g["geo_outlet_node"]),
           "length": _by_segment(g["geo_length"]), "inlet_radius": _by_segment(g["geo_inlet_radius"]),
           "outlet_radius": _by_segment(g["geo_outlet_radius"])}
    thr = g["r_thr"] * g["area_scale"] ** 0.5
    net = P.scaled_network(geo, lf, dp / 100, thr)
    target = P.desired_cf_pwv(age, mbp, g["mr_A"]["y"], g["mr_B"]["y"], g["mr_C"]["y"], g["mr_sbp"]["y"],
                              g["mr_dbp"]["y"], g["map_frac"], int(round(g["n_lo"])), int(round(g["n_hi"])),
                              g["age_grid_lo"], g["age_grid_hi"])
    k2 = g["k2_base"] * g["k2_factor"]
    k3 = P.optimal_k3(net, g["k1"], k2, g["k3_start"], g["rho"], target)
    return {"pwv_target": target, "k3": k3, "k2": k2,
            "pwv_expected": P.aortic_pwv(net, (g["k1"], k2, k3), g["rho"])}
