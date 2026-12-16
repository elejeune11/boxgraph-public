# Adapter (software: true): the summary statistics of Table 1 of charlton2019, computed from the released
# tables read from $BOXGRAPH_SOURCE. Our own code. For each row of Table 1 it takes the released column
# named below, keeps the subjects flagged plausible by the input curve `plausible` (or every subject, with
# settings.subjects 'all'), and returns the mean and the sample SD (n - 1) at each age (curves over age)
# and over all ages. Missing values (empty or NaN cells) are left out. Peripheral vascular compliance is
# not a released column: it is the sum of 'peripheral_c' over the segments of each subject's geo file.
import importlib.util
import os

_HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("pwdb_data_reader", os.path.join(_HERE, "_pwdb.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)

H = "pwdb_haemod_params.csv"
W = "pwdb_pw_indices.csv"
# Table 1 row -> (released table, column)
ROWS = {
    "hr": (H, "HR [bpm]"), "sv": (H, "SV [ml]"), "co": (H, "CO [l/min]"), "lvet": (H, "LVET [ms]"),
    "dpdt": (H, "dp/dt [mmHg/s]"), "pft": (H, "PFT [ms]"), "rfv": (H, "RFV [ml]"),
    "sbp_a": (H, "SBP_a [mmHg]"), "dbp_a": (H, "DBP_a [mmHg]"), "map_a": (H, "MAP_a [mmHg]"), "pp_a": (H, "PP_a [mmHg]"),
    "sbp_b": (H, "SBP_b [mmHg]"), "dbp_b": (H, "DBP_b [mmHg]"), "map_b": (H, "MBP_b [mmHg]"), "pp_b": (H, "PP_b [mmHg]"),
    "ppamp": (H, "PP_amp [ratio]"), "ap": (H, "AP [mmHg]"), "aix": (H, "AIx [%]"), "tr": (H, "Tr [ms]"),
    "pwv_a": (H, "PWV_a [m/s]"), "pwv_cf": (H, "PWV_cf [m/s]"), "pwv_br": (H, "PWV_br [m/s]"), "pwv_fa": (H, "PWV_fa [m/s]"),
    "dia_asc": (H, "dia_asca [mm]"), "dia_desc": (H, "dia_dta [mm]"), "dia_abd": (H, "dia_abda [mm]"),
    "len": (H, "Len [mm]"),
    "agi": (W, "Digital_AGI_mod"), "ri": (W, "Digital_RI"), "si": (W, "Digital_SI"),
    "svr": (H, "SVR [10^6 Pa s / m3]"),
    "pvc": ("geo", "peripheral_c"),
}


def _columns():
    by_file = {}
    for key, (f, c) in ROWS.items():
        by_file.setdefault(f, []).append(c)
    h = P.table(H, ["Subject Number", "age [years]"] + by_file[H])
    w = P.table(W, ["Subject Number"] + by_file[W])
    if h["Subject Number"] != w["Subject Number"]:
        raise ValueError("the haemodynamic and pulse wave index tables list different subjects")
    subjects = [int(s) for s in h["Subject Number"]]
    cols = {}
    for key, (f, c) in ROWS.items():
        if f == H:
            cols[key] = h[c]
        elif f == W:
            cols[key] = w[c]
        else:
            cols[key] = [sum(r[c] for r in P.geo(s)) for s in subjects]
    return subjects, h["age [years]"], cols


def run(inputs, settings):
    subjects, ages, cols = _columns()
    flag = dict(zip([int(round(x)) for x in inputs["plausible"]["x"]], inputs["plausible"]["y"]))
    if settings.get("subjects", "plausible") == "all":
        keep = [True] * len(subjects)
    else:
        keep = [flag[s] > 0.5 for s in subjects]
    out = {}
    for key, v in cols.items():
        means, sds = [], []
        for a in P.AGES:
            sel = [v[i] for i in range(len(v)) if keep[i] and ages[i] == a]
            means.append(P.mean(sel))
            sds.append(P.sd(sel))
        sel = [v[i] for i in range(len(v)) if keep[i]]
        out[key + "_mean"] = {"x": list(P.AGES), "y": means}
        out[key + "_sd"] = {"x": list(P.AGES), "y": sds}
        out[key + "_all"] = P.mean(sel)
        out[key + "_sd_all"] = P.sd(sel)
    return out
