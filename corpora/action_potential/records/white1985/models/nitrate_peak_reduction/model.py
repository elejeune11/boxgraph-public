def run(inputs, settings):
    g = [max(inputs[k]["y"]) for k in ("Ig_before", "Ig_after")]
    i = [min(inputs[k]["y"]) for k in ("I_before", "I_after")]      # the Na current is inward
    return {"r_g": 100.0 * (1.0 - g[1] / g[0]), "r_Na": 100.0 * (1.0 - i[1] / i[0])}
