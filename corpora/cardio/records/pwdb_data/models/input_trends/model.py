# Adapter (software: true): the age trends and spreads of the released model inputs, against which the
# Table A2 equations of charlton2019 can be set. Read from $BOXGRAPH_SOURCE; our own code. The baseline
# subject of an age is the one with every variation 0 (pwdb_model_variations.csv); a "+1 SD subject" has
# that one property at +1 and every other at 0.
#   SV: baseline sv [ml] (pwdb_model_configs.csv) fitted by least squares as a + b age; the per-subject SD
#     at each age, (sv(+1 SD) - sv(-1 SD))/2, fitted as c + d age.
#   MAP SD: (mbp(+1 SD) - mbp(-1 SD))/2 at each age, fitted as c + d age.
#   HR SD: (hr(+1 SD) - hr(-1 SD))/2 averaged over the ages.
#   25-yr subjects: hr, sv and lvet of the baseline and of the +/-1 SD subjects of HR, SV and LVET.
#   LVET: mean of the lvet column over all subjects, and the sample SD over each age's subjects, averaged
#     over the ages.
#   PVC: 100 x the 'pvc [scaling factor]' of the baselines, fitted as a + b age.
#   Proximal aortic length: 100 x baseline 'Len [mm]' (pwdb_haemod_params.csv) over that of the 25-yr
#     baseline, fitted as a + b age.
#   Diameter: 100 x the inlet radius of segment 1 (ascending aorta) in the baselines' geo files over the
#     25-yr baseline's, fitted as a + b age; its SD: 100 x (r(+1 SD) - r(-1 SD))/2 of the DIA subjects over
#     the 25-yr baseline radius, fitted as c + d age.
#   k3: baseline 'k3 [g/s^2/cm]' fitted as c0 + c1 age + c2 age^2.
import importlib.util
import os

_HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "pwdb_data_reader", os.path.join(_HERE, "..", "table1_stats", "_pwdb.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)


def run(inputs, settings):
    subjects, ages, var = P.variations()
    cfg = P.table("pwdb_model_configs.csv")
    hd = P.table("pwdb_haemod_params.csv", ["Subject Number", "Len [mm]"])
    if [int(s) for s in cfg["Subject Number"]] != subjects or [int(s) for s in hd["Subject Number"]] != subjects:
        raise ValueError("the released tables list different subjects")
    A = list(P.AGES)

    def at(col, age, **lv):
        return col[P.find(var, ages, age, **lv)]

    def half_range(col, prop, age):
        return (at(col, age, **{prop: 1}) - at(col, age, **{prop: -1})) / 2.0

    sv, hr, mbp, lvet = cfg["sv [ml]"], cfg["hr [bpm]"], cfg["mbp [mmHg]"], cfg["lvet [ms]"]
    sv_a, sv_b = P.polyfit(A, [at(sv, a) for a in A], 1)
    sv_c, sv_d = P.polyfit(A, [half_range(sv, "SV", a) for a in A], 1)
    map_c, map_d = P.polyfit(A, [half_range(mbp, "MBP", a) for a in A], 1)
    pvc_a, pvc_b = P.polyfit(A, [100.0 * at(cfg["pvc [scaling factor]"], a) for a in A], 1)
    L25 = at(hd["Len [mm]"], 25)
    len_a, len_b = P.polyfit(A, [100.0 * at(hd["Len [mm]"], a) / L25 for a in A], 1)

    def r_asc(i):
        return P.geo(subjects[i])[0]["inlet_radius"]

    r25 = r_asc(P.find(var, ages, 25))
    dia_a, dia_b = P.polyfit(A, [100.0 * r_asc(P.find(var, ages, a)) / r25 for a in A], 1)
    dia_c, dia_d = P.polyfit(A, [100.0 * (r_asc(P.find(var, ages, a, DIA=1)) - r_asc(P.find(var, ages, a, DIA=-1))) / 2.0 / r25
                                 for a in A], 1)
    k3_0, k3_1, k3_2 = P.polyfit(A, [at(cfg["k3 [g/s^2/cm]"], a) for a in A], 2)
    lvet_sd = P.mean([P.sd([lvet[i] for i in range(len(ages)) if ages[i] == a]) for a in A])
    return {
        "sv_a": sv_a, "sv_b": sv_b, "sv_sd_c": sv_c, "sv_sd_d": sv_d,
        "map_sd_c": map_c, "map_sd_d": map_d,
        "hr_sd": P.mean([half_range(hr, "HR", a) for a in A]),
        "hr_25": at(hr, 25), "hr_25_hi": at(hr, 25, HR=1), "hr_25_lo": at(hr, 25, HR=-1),
        "sv_25": at(sv, 25), "sv_25_hi": at(sv, 25, SV=1), "sv_25_lo": at(sv, 25, SV=-1),
        "lvet_25": at(lvet, 25), "lvet_25_hi": at(lvet, 25, LVET=1), "lvet_25_lo": at(lvet, 25, LVET=-1),
        "lvet_mean": P.mean(lvet), "lvet_sd": lvet_sd,
        "pvc_pct_a": pvc_a, "pvc_pct_b": pvc_b,
        "len_pct_a": len_a, "len_pct_b": len_b,
        "dia_pct_a": dia_a, "dia_pct_b": dia_b, "dia_sd_pct_c": dia_c, "dia_sd_pct_d": dia_d,
        "k3_c0": k3_0, "k3_c1": k3_1, "k3_c2": k3_2,
    }
