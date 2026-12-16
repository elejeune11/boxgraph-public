def run(inputs, settings):
    membrane = inputs["n_neurons"] * inputs["n_currents"]
    return {"membrane": membrane, "total": membrane + inputs["n_syn"]}
