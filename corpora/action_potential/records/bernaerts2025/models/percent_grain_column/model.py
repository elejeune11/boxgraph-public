# A percentage of N simulations must be 100 k / N for an integer k. The model returns, for each printed
# percentage, the nearest such value; it agrees with the printed one at the printed precision only if the
# printed percentage can arise from N simulations (a granularity check on the paper's own numbers).


def run(inputs, settings):
    n = int(round(inputs["n_cells"] * inputs["n_per_cell"]))
    x, y = inputs["P"]["x"], inputs["P"]["y"]
    return {"P_k": {"x": list(x), "y": [100.0 * round(p * n / 100.0) / n for p in y]}}
