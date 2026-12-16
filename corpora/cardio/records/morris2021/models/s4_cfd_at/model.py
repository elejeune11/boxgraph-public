# The table row whose pressure equals dP (to 1e-6 mmHg); no interpolation: a missing row is an error.
def run(inputs, settings):
    xs, ys = inputs["T"]["x"], inputs["T"]["y"]
    for x, y in zip(xs, ys):
        if abs(x - inputs["dP"]) <= 1e-6:
            return {"Q": y}
    raise ValueError(f"no Table S4 row at dP = {inputs['dP']}")
