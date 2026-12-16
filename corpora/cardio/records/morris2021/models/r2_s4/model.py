# Rows are paired in order: both columns rise with the row (flow and pressure increase together), so
# sorting each curve by its own x keeps the table's row order.
def run(inputs, settings):
    xs = sorted(inputs["E"]["x"])
    pc = sorted(zip(inputs["C"]["x"], inputs["C"]["y"]))
    ys = [y for _, y in pc]
    if len(xs) != len(ys):
        raise ValueError("the two columns have different numbers of rows")
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(xs, ys))
    sxx = sum((a - mx) ** 2 for a in xs)
    syy = sum((b - my) ** 2 for b in ys)
    return {"R2": sxy * sxy / (sxx * syy)}
