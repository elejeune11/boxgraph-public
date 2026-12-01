# RMC = <r^2>/(4 dt): a quarter of the slope of the MSD fitted over the first half of the curve.


def run(inputs, settings):
    return {"rmc": inputs["msd"] / (4.0 * inputs["dt"])}


def symbolic():
    import sympy as sp
    msd, dt = sp.symbols("msd dt", positive=True)
    return {"rmc": msd / (4 * dt)}
