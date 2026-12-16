def run(inputs, settings):
    ranks = inputs["rank"]["y"]
    return {"n_first": float(sum(1 for r in ranks if abs(r - 1.0) < 1e-9))}
