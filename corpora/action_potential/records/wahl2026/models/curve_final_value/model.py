def run(inputs, settings):
    xs, ys = inputs["curve"]["x"], inputs["curve"]["y"]
    i = max(range(len(xs)), key=lambda j: xs[j])
    return {"final": ys[i]}
