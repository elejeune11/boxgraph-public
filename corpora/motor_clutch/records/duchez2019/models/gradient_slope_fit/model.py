# Line of best fit E(x) = G x + E0 through the stiffness points; ordinary (unweighted) least squares.
# E in kPa, x in um; G returned in Pa/um (1 kPa/um = 1000 Pa/um).


def run(inputs, settings):
    xs = inputs["E"]["x"]
    ys = inputs["E"]["y"]
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx = sum((x - mx) ** 2 for x in xs)
    return {"G": 1000.0 * sxy / sxx}
