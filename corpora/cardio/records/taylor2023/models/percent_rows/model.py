# Row by row: pct = 100 n / N, with one group size N for the whole column.
def run(inputs, settings):
    n = inputs["n"]
    N = inputs["N"]
    return {"pct": {"x": list(n["x"]), "y": [100.0 * v / N for v in n["y"]]}}
