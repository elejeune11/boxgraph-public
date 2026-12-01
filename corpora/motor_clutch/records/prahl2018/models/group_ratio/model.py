# fold = U(i_ref) / U(i_test), the group means at two category positions.


def run(inputs, settings):
    m = {int(round(float(x))): y for x, y in zip(inputs["U"]["x"], inputs["U"]["y"])}
    return {"fold": m[int(round(inputs["i_ref"]))] / m[int(round(inputs["i_test"]))]}
