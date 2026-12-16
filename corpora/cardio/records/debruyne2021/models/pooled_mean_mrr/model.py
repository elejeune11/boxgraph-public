def run(inputs, settings):
    n = [inputs["n1"], inputs["n2"], inputs["n3"]]
    m = [inputs["m1"], inputs["m2"], inputs["m3"]]
    return {"m": sum(a * b for a, b in zip(n, m)) / sum(n)}
