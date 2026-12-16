def run(inputs, settings):
    hr = dict(zip(inputs["HR"]["x"], inputs["HR"]["y"]))
    sv = dict(zip(inputs["SV"]["x"], inputs["SV"]["y"]))
    xs = sorted(x for x in hr if x in sv)
    # beats/min x mL = mL/min; / 1000 -> L/min
    return {"CO": {"x": xs, "y": [hr[x] * sv[x] / 1000.0 for x in xs]}}
