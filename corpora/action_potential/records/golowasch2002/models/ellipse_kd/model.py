# The mean plus k standard deviations, placed at the x positions of `at`.
def run(inputs, settings):
    xs = list(inputs["at"]["x"])
    v = float(inputs["mean"]) + float(settings.get("k", 0)) * float(inputs["sd"])
    return {"g": {"x": xs, "y": [v] * len(xs)}}
