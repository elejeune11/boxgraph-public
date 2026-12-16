def run(inputs, settings):
    a, n, k = inputs["alpha"], inputs["n_cand"], inputs["k"]
    if abs(k) < 1e-9:
        return {"share": 1.0 / n}
    if abs(k - 1) < 1e-9:
        return {"share": a + (1.0 - a) / n}
    raise ValueError("defined only at iterations 0 and 1")
