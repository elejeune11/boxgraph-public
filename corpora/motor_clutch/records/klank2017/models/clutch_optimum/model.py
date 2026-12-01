# The x of the highest point of a curve (the simulated clutch numbers are discrete).


def run(inputs, settings):
    c = inputs["mu"]
    i = max(range(len(c["y"])), key=lambda k: c["y"][k])
    return {"Nc_opt": c["x"][i]}
