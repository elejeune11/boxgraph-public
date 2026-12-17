# Totals of a component table: the sum of the per-component parameter counts and the number of rows.


def run(inputs, settings):
    y = list(inputs["k"]["y"])
    return {"n_params": float(sum(y)), "n_components": float(len(y))}
