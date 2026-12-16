# Adapter (software: true): which virtual subjects have physiologically plausible blood pressures, by the
# rule charlton2019 states in words (p. 5) and the released pwdb code applies (export_pwdb.m,
# compare_simulated_vs_literature and calc_overall_stats, pwdb_code record), run on the released tables
# read from $BOXGRAPH_SOURCE. Our own code:
#   for each of seven pressures (brachial SBP, DBP, PP and MAP, aortic SBP and PP, PPamp) and each age,
#   the male and female reference means and SDs (inputs, curves over age) are pooled into one mean and SD
#   of the combined group (n-weighted sums of x and x^2); a subject is implausible if its value lies
#   outside pooled mean +/- z SD (z = 2.575, the 99% interval) for any of the seven.
#   Brachial and aortic pressures are the pulse wave index columns Brachial_SBP_V, Brachial_DBP,
#   Brachial_PP, Brachial_MBP, AorticRoot_SBP_V, AorticRoot_PP; PPamp is the haemodynamic column PP_amp.
import importlib.util
import math
import os

_HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "pwdb_data_reader", os.path.join(_HERE, "..", "table1_stats", "_pwdb.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)

# reference -> (released table, column)
SIM = {
    "SBPb": ("pwdb_pw_indices.csv", "Brachial_SBP_V"), "DBPb": ("pwdb_pw_indices.csv", "Brachial_DBP"),
    "PPb": ("pwdb_pw_indices.csv", "Brachial_PP"), "MBPb": ("pwdb_pw_indices.csv", "Brachial_MBP"),
    "SBPa": ("pwdb_pw_indices.csv", "AorticRoot_SBP_V"), "PPa": ("pwdb_pw_indices.csv", "AorticRoot_PP"),
    "PPamp": ("pwdb_haemod_params.csv", "PP_amp [ratio]"),
}


def _at(curve, age):
    for x, y in zip(curve["x"], curve["y"]):
        if abs(x - age) < 1e-9:
            return y
    raise ValueError(f"no reference value at age {age}")


def _pooled(inputs, p, age):
    nm, nf = _at(inputs["n_male"], age), _at(inputs["n_female"], age)
    mm, sm = _at(inputs[p + "_male_mean"], age), _at(inputs[p + "_male_sd"], age)
    mf, sf = _at(inputs[p + "_female_mean"], age), _at(inputs[p + "_female_sd"], age)
    sx_f, sx_m = mf * nf, mm * nm
    sxx_f = sf ** 2 * (nf - 1) + sx_f ** 2 / nf
    sxx_m = sm ** 2 * (nm - 1) + sx_m ** 2 / nm
    tn, tx, txx = nm + nf, sx_f + sx_m, sxx_f + sxx_m
    return tx / tn, math.sqrt((txx - tx ** 2 / tn) / (tn - 1))


def run(inputs, settings):
    z = inputs["z"]
    pw = P.table("pwdb_pw_indices.csv", ["Subject Number", "Age"] + [c for f, c in SIM.values() if f == "pwdb_pw_indices.csv"])
    hd = P.table("pwdb_haemod_params.csv", ["Subject Number", "age [years]", "PP_amp [ratio]"])
    if pw["Subject Number"] != hd["Subject Number"] or pw["Age"] != hd["age [years]"]:
        raise ValueError("the pulse wave index and haemodynamic tables list different subjects")
    subjects = [int(s) for s in pw["Subject Number"]]
    ages = pw["Age"]
    implausible = [False] * len(subjects)
    for p, (f, c) in SIM.items():
        v = pw[c] if f == "pwdb_pw_indices.csv" else hd[c]
        for a in P.AGES:
            m, s = _pooled(inputs, p, a)
            lo, hi = m - z * s, m + z * s
            for i in range(len(subjects)):
                if ages[i] == a and (v[i] < lo or v[i] > hi):
                    implausible[i] = True
    n_imp = sum(implausible)
    per_age = [sum(1 for i in range(len(subjects)) if ages[i] == a and not implausible[i]) for a in P.AGES]
    n_age = [sum(1 for i in range(len(subjects)) if ages[i] == a) for a in P.AGES]
    imp_25 = n_age[0] - per_age[0]
    imp_75 = n_age[-1] - per_age[-1]
    return {
        "plausible": {"x": [float(s) for s in subjects], "y": [0.0 if b else 1.0 for b in implausible]},
        "n_implausible": float(n_imp),
        "n_plausible": float(len(subjects) - n_imp),
        "plausible_by_age": {"x": list(P.AGES), "y": [float(n) for n in per_age]},
        "pct_of_group_25": 100.0 * imp_25 / n_age[0],
        "pct_of_group_75": 100.0 * imp_75 / n_age[-1],
        "share_25": 100.0 * imp_25 / n_imp,
        "share_75": 100.0 * imp_75 / n_imp,
    }
