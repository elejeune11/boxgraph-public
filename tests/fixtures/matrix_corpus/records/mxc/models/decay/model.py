def run(inputs, settings):
    tau = inputs["a"] * (1 + inputs["x"] / 10.0)
    ts = [0.0, 2.0, 4.0, 6.0]
    return {"s": {"x": ts, "y": [1.0 / (1.0 + t / tau) for t in ts]}}
