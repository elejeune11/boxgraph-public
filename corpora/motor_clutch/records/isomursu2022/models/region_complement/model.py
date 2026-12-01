"""The share of cells on the other kind of region: 100 % minus the given share, point by point."""


def run(inputs, settings):
    f = inputs["f"]
    return {"g": {"x": list(f["x"]), "y": [100.0 - y for y in f["y"]]}}
