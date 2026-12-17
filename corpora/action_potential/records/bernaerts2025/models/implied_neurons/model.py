def run(inputs, settings):
    ys = [y for y in inputs["F"]["y"] if y is not None]
    return {"n": sum(ys) / (inputs["n_runs"] * inputs["n_top"])}
