def run(inputs, settings):
    return {"g": (inputs["tau_max"] - inputs["tau_min"]) / (inputs["x_right"] - inputs["x_left"])}


def symbolic():
    import sympy as sp
    tau_min, tau_max, x_left, x_right = sp.symbols("tau_min tau_max x_left x_right")
    return {"g": (tau_max - tau_min) / (x_right - x_left)}
