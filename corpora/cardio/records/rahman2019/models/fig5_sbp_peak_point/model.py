def run(inputs, settings):
    c = inputs["SBP"]
    # the value of the curve at category 4 (Peak) of the categorical axis
    for xi, yi in zip(c["x"], c["y"]):
        if abs(xi - 4) < 0.01:
            return {"SBP_peak": yi}
    raise ValueError("no point at category 4")
