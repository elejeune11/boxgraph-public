def run(inputs, settings):
    return {"ENa": inputs["Er_abs"] + inputs["VNa"]}


def symbolic():
    import sympy as sp
    Er_abs, VNa = sp.symbols("Er_abs VNa", real=True)
    return {"ENa": Er_abs + VNa}
