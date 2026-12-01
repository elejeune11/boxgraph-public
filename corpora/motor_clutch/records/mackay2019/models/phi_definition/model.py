def run(inputs, settings):
    return {"phi": inputs["CP"] / inputs["rho"] - (1 - inputs["delta"]) / inputs["Kon"]}
