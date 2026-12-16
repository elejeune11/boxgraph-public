# Mean of the plotted segment ratios (group / normal men, BSA-normalized area), as a percent
# difference: reduction for a group below normal men, excess for one above.


def run(inputs, settings):
    y = inputs["r"]["y"]
    m = sum(y) / len(y)
    return {"reduction": 100.0 * (1.0 - m), "excess": 100.0 * (m - 1.0), "n": float(len(y))}
