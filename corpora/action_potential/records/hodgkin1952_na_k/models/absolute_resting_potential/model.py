def run(inputs, settings):
    return {"Er_abs": inputs["Er_meas"] + inputs["Ej"]}


def symbolic():
    import sympy as sp
    Er_meas, Ej = sp.symbols("Er_meas Ej", real=True)
    return {"Er_abs": Er_meas + Ej}
