# The table row whose flow equals Q (to 1e-6 mL/min); no interpolation: a missing row is an error.
def run(inputs, settings):
    xs, ys = inputs["T"]["x"], inputs["T"]["y"]
    for x, y in zip(xs, ys):
        if abs(x - inputs["Q"]) <= 1e-6:
            return {"dP": y}
    raise ValueError(f"no Table S4 row at Q = {inputs['Q']}")
