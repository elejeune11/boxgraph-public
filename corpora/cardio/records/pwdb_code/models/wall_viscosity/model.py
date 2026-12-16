"""Port (our code) of lines 1646-1647 of calculate_pwdb_input_parameters.m (pwdb v0.1): the wall
viscosity constants of the baseline (no variation of gamma in the pwdb configuration), Mynard 2015's
b0 = 400 g/s and b1 = 100 g cm/s each multiplied by 1.5."""


def run(inputs, settings):
    return {"b0": inputs["b0_base"] * inputs["factor"], "b1": inputs["b1_base"] * inputs["factor"]}


def symbolic():
    import sympy as sp
    b0_base, b1_base, factor = sp.symbols("b0_base b1_base factor", positive=True)
    return {"b0": b0_base * factor, "b1": b1_base * factor}
