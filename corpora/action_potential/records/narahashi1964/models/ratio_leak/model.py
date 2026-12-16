# Row-by-row ratio of a conductance to its control value, at the rows of the numerator.
def run(inputs, settings):
    den = dict(zip(inputs["den"]["x"], inputs["den"]["y"]))
    xs = list(inputs["num"]["x"])
    ys = [n / den[x] for x, n in zip(xs, inputs["num"]["y"])]
    return {"ratio": {"x": xs, "y": ys}}
