# 1/tau for each printed time constant, placed at the K_o of the plotted point of the same rank in K_o.


def run(inputs, settings):
    pts = sorted([*zip(inputs["tau"]["x"], inputs["tau"]["y"]), (inputs["Ko_bulk"], inputs["tau_bulk"])])
    x = inputs["plotted"]["x"]
    if len(x) != len(pts) or list(x) != sorted(x):
        raise ValueError("one plotted point is needed for each time constant, in order of K_o")
    return {"rate": {"x": list(x), "y": [1 / t for _, t in pts]}}
