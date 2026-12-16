def run(inputs, settings):
    xs, ys = inputs["E"]["x"], inputs["E"]["y"]
    i = max(range(len(xs)), key=lambda k: xs[k])
    return {"E_end": ys[i]}
