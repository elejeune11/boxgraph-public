# (Va - Vl) gl = Ia and (Vb - Vl) gl = Ib. uA/cm^2 per mV is mmho/cm^2.


def run(inputs, settings):
    gl = (inputs["Ib"] - inputs["Ia"]) / (inputs["Vb"] - inputs["Va"])
    Vl = inputs["Va"] - inputs["Ia"] / gl
    return {"gl": gl, "Vl": Vl}


def symbolic():
    import sympy as sp
    Va, Ia, Vb, Ib = sp.symbols("Va Ia Vb Ib", real=True)
    gl = (Ib - Ia) / (Vb - Va)
    return {"gl": gl, "Vl": Va - Ia / gl}
