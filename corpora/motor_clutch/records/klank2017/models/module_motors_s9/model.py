# Eq. S9: nm,j+1 = n*m (Nm - sum nm,j)/Nm (no rounding to an integer is printed).


def run(inputs, settings):
    return {"nm_new": inputs["nm_max"] * (inputs["Nm"] - inputs["nm_used"]) / inputs["Nm"]}


def symbolic():
    import sympy as sp
    nm_max, Nm, nm_used = sp.symbols("nm_max Nm nm_used", positive=True)
    return {"nm_new": nm_max * (Nm - nm_used) / Nm}
