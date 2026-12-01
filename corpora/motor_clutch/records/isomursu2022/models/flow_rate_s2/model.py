# Eqs. S2-S3: vm = v*m (1 - Fs/(nm Fm)), as printed (no clipping at zero is printed).


def run(inputs, settings):
    return {"v": inputs["vm"] * (1.0 - inputs["Fs"] / (inputs["nm"] * inputs["Fm"]))}


def symbolic():
    import sympy as sp
    vm, Fs, nm, Fm = sp.symbols("vm Fs nm Fm", positive=True)
    return {"v": vm * (1 - Fs / (nm * Fm))}
