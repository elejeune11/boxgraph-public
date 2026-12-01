# y = U(c): the group mean at drug concentration c (matched to 0.1% of c).


def run(inputs, settings):
    c = float(inputs["c"])
    for x, y in zip(inputs["U"]["x"], inputs["U"]["y"]):
        if abs(float(x) - c) <= 1e-3 * max(c, 1e-9):
            return {"y": y}
    raise ValueError(f"no point at concentration {c}")
