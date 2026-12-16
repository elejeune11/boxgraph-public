def run(inputs, settings):
    return {"T": inputs["duration"] / inputs["dt"]}


def symbolic():
    import sympy as sp
    duration, dt = sp.symbols("duration dt", positive=True)
    return {"T": duration / dt}
