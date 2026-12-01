# Mean of a histogram: bin centres (x) weighted by the bin frequencies (y). The bins are taken as
# printed; values binned at their centre, so the mean of the binned data, not of the raw increments.


def run(inputs, settings):
    U = inputs["U"]
    xs, fs = [float(x) for x in U["x"]], [float(y) for y in U["y"]]
    total = sum(fs)
    if total <= 0:
        raise ValueError("empty histogram")
    return {"mean": sum(x * f for x, f in zip(xs, fs)) / total}
