# In each regime of Fig. 11 the strength is linear in ln(loading rate) with slope kBT/x_ts (p. 13); the
# slope of a straight stretch (least squares through its points) gives x_ts = kBT/slope.
def run(inputs, settings):
    xs, ys = inputs["strength"]["x"], inputs["strength"]["y"]
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    return {"xts": inputs["kT"] / slope}
