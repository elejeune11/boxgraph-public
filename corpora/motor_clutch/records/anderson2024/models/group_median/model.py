import statistics


def run(inputs, settings):
    xs = [float(a) for a in inputs["values"]["x"]]
    ys = [float(b) for b in inputs["values"]["y"]]
    groups = sorted(set(xs))
    return {"median": {"x": groups, "y": [statistics.median([y for x, y in zip(xs, ys) if x == g]) for g in groups]}}
