# y = U(E): the group mean at the gel modulus E (matched to 0.1% of E).


def run(inputs, settings):
    E = float(inputs["E"])
    for x, y in zip(inputs["U"]["x"], inputs["U"]["y"]):
        if abs(float(x) - E) <= 1e-3 * E:
            return {"y": y}
    raise ValueError(f"no point at modulus {E}")
