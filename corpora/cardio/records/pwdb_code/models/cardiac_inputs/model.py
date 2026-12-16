"""Port (our code) of the cardiac inputs of one age in calculate_pwdb_input_parameters.m (pwdb v0.1):
HR mean (lines 2002-2004, pchip with extrapolation, line 2225), HR SD (lines 2008-2025, pooled),
SV mean and SD (lines 1988-1997 and the linear fits of lines 2216-2220), and LVET of every subject at that
age (lines 1348-1382: Weissler regression, predict at Alpha 0.3173, then each age normalised to mean 282 ms
and SD 282 x 24.43/295.29 ms over all its subjects). The shared arithmetic is in ../pwdb_inputs/_port.py.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pwdb_inputs"))
import _port as P  # noqa: E402


def run(inputs, settings):
    age = inputs["age"]
    hr = P.hr_mean(age, inputs["yashin_px"]["x"], inputs["yashin_px"]["y"], inputs["hr_axis_lo"],
                   inputs["hr_axis_span"], inputs["px_lo"], inputs["px_hi"])
    hr_sd = P.hr_sd_pooled(inputs["pet_mean"]["y"], inputs["pet_sd"]["y"], inputs["pet_n"]["y"])
    a, b, c, d = P.sv_equations(inputs["su_a"], inputs["su_b"], inputs["sl_a"], inputs["sl_b"],
                                inputs["age_lo"], inputs["age_hi"], inputs["q_lo"], inputs["q_hi"])
    sv, sv_sd = a + b * age, c + d * age
    k = inputs["n_sd"]
    predict = P.lvet_regression(inputs["w_hr"]["y"], inputs["w_sv"]["y"], [1000 * v for v in inputs["w_lvet"]["y"]])
    sd_target = inputs["lvet_mean"] * inputs["g_sd"] / inputs["g_mean"]          # line 1361
    n_other = int(round(inputs["n_varied"])) - 3                                  # dia, mbp, pwv
    lv, lvet_sd_all = P.lvet_design(predict, inputs["alpha"], hr, k * hr_sd, sv, k * sv_sd,
                                    inputs["lvet_mean"], sd_target, n_other)
    return {"hr": hr, "hr_sd": hr_sd, "hr_lo": hr - k * hr_sd, "hr_hi": hr + k * hr_sd,
            "sv": sv, "sv_sd": sv_sd, "sv_lo": sv - k * sv_sd, "sv_hi": sv + k * sv_sd,
            "lvet": lv[(0.0, 0.0, 0.0)], "lvet_lvet_lo": lv[(0.0, 0.0, -1.0)], "lvet_lvet_hi": lv[(0.0, 0.0, 1.0)],
            "lvet_hr_lo": lv[(-1.0, 0.0, 0.0)], "lvet_hr_hi": lv[(1.0, 0.0, 0.0)],
            "lvet_sv_lo": lv[(0.0, -1.0, 0.0)], "lvet_sv_hi": lv[(0.0, 1.0, 0.0)],
            "lvet_sd_all": lvet_sd_all, "lvet_sd_target": sd_target}
