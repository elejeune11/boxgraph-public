def run(inputs, settings):
    per = inputs["n_pc"] + inputs["n_off"]
    return {"per_protocol": per, "total": inputs["P"] * per}
