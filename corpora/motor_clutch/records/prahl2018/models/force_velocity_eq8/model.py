# Linear force-velocity relation of the motors against substrate and microtubule load (STAR Methods Eq. 8).
def run(inputs, settings):
    i = inputs
    load = i["kMT"] * i["xMT"] + i["ksub"] * i["xsub"]
    return {"vflow": i["vm"] * (1.0 - load / (i["Fm"] * i["nm"]))}


def symbolic():
    import sympy as sp
    vm, kMT, xMT, ksub, xsub, Fm, nm = sp.symbols("vm kMT xMT ksub xsub Fm nm", positive=True)
    return {"vflow": vm * (1 - (kMT * xMT + ksub * xsub) / (Fm * nm))}
