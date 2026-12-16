def run(inputs, settings):
    ys = inputs["g"]["y"]
    return {"g_mean": sum(ys) / len(ys)}
