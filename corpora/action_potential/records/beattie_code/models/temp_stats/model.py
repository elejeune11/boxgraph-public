"""Mean, lowest and highest of the per-recording temperatures the scripts assign (our code)."""


def run(inputs, settings):
    y = [float(v) for v in inputs["T"]["y"]]
    return {"T_mean": sum(y) / len(y), "T_min": min(y), "T_max": max(y)}
