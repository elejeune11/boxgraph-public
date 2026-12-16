# Adapter (software: true): the design of the released database, counted from the tables read from
# $BOXGRAPH_SOURCE. Our own code: number of subjects (rows of pwdb_model_variations.csv), of ages, of
# subjects per age (smallest and largest), of distinct combinations of the six variations at each age
# (smallest), of varied properties (variation columns), of levels a variation takes (distinct values over
# all variation columns), of geometry files in geo/, and of segments (rows) in each geometry file (fewest and
# most over the subjects).
import importlib.util
import os

_HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "pwdb_data_reader", os.path.join(_HERE, "..", "table1_stats", "_pwdb.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)


def run(inputs, settings):
    subjects, ages, var = P.variations()
    groups = sorted(set(ages))
    per_age = [sum(1 for a in ages if a == g) for g in groups]
    combos = [len({tuple(var[k][i] for k in P.VARIED) for i in range(len(ages)) if ages[i] == g}) for g in groups]
    levels = {var[k][i] for k in P.VARIED for i in range(len(ages))}
    n_seg = [len(P.geo(s)) for s in subjects]
    return {
        "n_segments_min": float(min(n_seg)),
        "n_segments_max": float(max(n_seg)),
        "n_subjects": float(len(subjects)),
        "n_ages": float(len(groups)),
        "n_per_age_min": float(min(per_age)),
        "n_per_age_max": float(max(per_age)),
        "n_combinations_min": float(min(combos)),
        "n_properties": float(len(P.VARIED)),
        "n_levels": float(len(levels)),
        "n_geo_files": float(len(P.geo_files())),
    }
