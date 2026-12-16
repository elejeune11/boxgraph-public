# Median of a binned distribution: bins centred at the curve's x values, width bin_width (mmHg);
# frequencies normalised to sum 1; linear interpolation of the cumulative within the median bin.
# The single output point is placed at the oxygen demand M0 the histogram belongs to.


def run(inputs, settings):
    w = float(settings["bin_width"])
    pts = sorted(zip(inputs["hist"]["x"], inputs["hist"]["y"]))
    total = sum(max(f, 0.0) for _, f in pts)
    cum = 0.0
    median = None
    for x, f in pts:
        f = max(f, 0.0) / total
        if cum + f >= 0.5 and f > 0:
            median = (x - w / 2) + w * (0.5 - cum) / f
            break
        cum += f
    return {"median": {"x": [inputs["M0"]], "y": [median]}}
