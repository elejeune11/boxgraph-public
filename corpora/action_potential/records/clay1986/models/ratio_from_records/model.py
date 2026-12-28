# Ratios b/a, placed at the potentials of the plotted points, which run from the least to the most negative.


def run(inputs, settings):
    x = list(inputs["plotted"]["x"])
    names = ("60", "80", "100", "120")
    if len(x) != len(names) or x != sorted(x, reverse=True):
        raise ValueError("one plotted ratio is needed for each potential, from the least negative")
    return {"ratio": {"x": x, "y": [inputs["b" + n] / inputs["a" + n] for n in names]}}
