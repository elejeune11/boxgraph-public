def run(inputs, settings):
    return {"A0": inputs["h"] ** 2 * (inputs["CP"] / inputs["rho"] - 1 / inputs["Kon"])}
