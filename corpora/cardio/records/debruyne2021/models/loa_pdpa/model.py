def run(inputs, settings):
    d, sd, k = inputs["d"], inputs["sd"], inputs["k"]
    return {"ULA": d + k * sd, "LLA": d - k * sd}
