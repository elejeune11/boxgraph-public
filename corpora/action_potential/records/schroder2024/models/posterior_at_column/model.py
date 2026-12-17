# The value of a plotted model posterior (a curve over column index) at column k.


def run(inputs, settings):
    k = float(settings["k"])
    for x, y in zip(inputs["post"]["x"], inputs["post"]["y"]):
        if abs(x - k) < 1e-9:
            return {"p": y}
    raise ValueError(f"no plotted posterior at column {k}")
