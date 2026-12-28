def run(inputs, settings):
    top = [min(zip(inputs[k]["x"], inputs[k]["y"]))[1] for k in ("h", "h0")]
    return {"attenuation": 100.0 * (1.0 - top[0] / top[1])}
