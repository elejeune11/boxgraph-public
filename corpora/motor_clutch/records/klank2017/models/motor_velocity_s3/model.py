# Eq. S3: vm,j = v*m (1 - Fj/(nm,j Fm)). Units: nm/s, pN. No clamp beyond stall: as printed.


def run(inputs, settings):
    return {"vm_j": inputs["vm"] * (1.0 - inputs["Fj"] / (inputs["nm"] * inputs["Fm"]))}


def symbolic():
    import sympy as sp
    vm, Fj, nm, Fm = sp.symbols("vm Fj nm Fm", positive=True)
    return {"vm_j": vm * (1 - Fj / (nm * Fm))}
