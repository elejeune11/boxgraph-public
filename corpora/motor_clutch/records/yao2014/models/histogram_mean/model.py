def run(inputs, settings):
    d = inputs["H"]["x"]
    n = inputs["H"]["y"]
    return {"mean": sum(a * b for a, b in zip(d, n)) / sum(n)}
