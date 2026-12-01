# An external force f tilts the landscape by -f x (Fig. 10). In units of kBT against x in nm, the tilt is a
# straight line of slope -f/kBT, so the force a drawn line stands for is f = -kBT * slope, the slope by least
# squares through the line's points.
def run(inputs, settings):
    xs, ys = inputs["line"]["x"], inputs["line"]["y"]
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    return {"f": -inputs["kT"] * slope}
