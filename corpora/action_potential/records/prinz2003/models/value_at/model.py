# The printed count at each x of `at` (the histogram bar it describes).
def run(inputs, settings):
    xs = list(inputs["at"]["x"])
    return {"n": {"x": xs, "y": [float(inputs["v"])] * len(xs)}}
