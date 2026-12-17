"""Cell-specific against averaged-data model errors (Table F12), cell by cell: how many cells the
cell-specific model has the smaller error in, the largest reduction 100 (1 - e_spec / e_aver) %, and
the largest excess 100 (e_spec / e_aver - 1) % among cells where the averaged model is better."""


def run(inputs, settings):
    spec = dict(zip([round(x) for x in inputs["spec"]["x"]], inputs["spec"]["y"]))
    aver = dict(zip([round(x) for x in inputs["aver"]["x"]], inputs["aver"]["y"]))
    first, last = settings.get("first_cell", 1), settings.get("last_cell", 9)
    cells = [c for c in sorted(spec) if c in aver and first <= c <= last]
    better = [c for c in cells if spec[c] < aver[c]]
    worse = [c for c in cells if spec[c] > aver[c]]
    reduction = max(100.0 * (1.0 - spec[c] / aver[c]) for c in better) if better else None
    excess = max(100.0 * (spec[c] / aver[c] - 1.0) for c in worse) if worse else None
    return {"n_better": float(len(better)), "max_reduction": reduction, "worst_excess": excess}
