# Arithmetic mean of the ratios of the rows at each concentration, concentrations in row order.
def run(inputs, settings):
    conc = dict(zip(inputs["conc"]["x"], inputs["conc"]["y"]))
    groups = {}
    for x, r in zip(inputs["ratio"]["x"], inputs["ratio"]["y"]):
        groups.setdefault(conc[x], []).append(r)
    xs = list(groups)
    return {"mean": {"x": xs, "y": [sum(groups[c]) / len(groups[c]) for c in xs]}}
