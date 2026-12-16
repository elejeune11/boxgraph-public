"""Port (our code) of the pressure inputs of one age in calculate_pwdb_input_parameters.m (pwdb v0.1):
MAP and DBP means by pchip interpolation with extrapolation of the McEniery decade values (lines 2149-2163,
'complex' change, line 2225) and their SDs by linear fits (line 2227); mean +/- 1 SD as well."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pwdb_inputs"))
import _port as P  # noqa: E402


def run(inputs, settings):
    age = inputs["age"]
    m, d = inputs["map_lit"], inputs["dbp_lit"]
    ms, ds = inputs["map_sd_lit"], inputs["dbp_sd_lit"]
    p1, p2 = P.poly1(ms["x"], ms["y"])
    q1, q2 = P.poly1(ds["x"], ds["y"])
    mbp = float(P.pchip_extrap(m["x"], m["y"], age))
    dbp = float(P.pchip_extrap(d["x"], d["y"], age))
    map_sd, dbp_sd = p1 * age + p2, q1 * age + q2
    return {"mbp": mbp, "mbp_lo": mbp - map_sd, "mbp_hi": mbp + map_sd, "map_sd": map_sd,
            "dbp": dbp, "dbp_lo": dbp - dbp_sd, "dbp_hi": dbp + dbp_sd, "dbp_sd": dbp_sd}
