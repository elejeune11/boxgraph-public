# The plotted value of a curve over the number of training samples at the point x == n.


def run(inputs, settings):
    n = inputs["n"]
    for x, y in zip(inputs["rmse"]["x"], inputs["rmse"]["y"]):
        if abs(x - n) <= 1e-6 * n:
            return {"value": y}
    raise ValueError(f"no plotted point at {n} training samples")
