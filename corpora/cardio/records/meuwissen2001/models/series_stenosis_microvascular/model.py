# The electrical analog of Fig. 2A: one flow Q through the stenosis resistance Rs and the microvascular
# resistance Rm in series, driven by aortic pressure Pa against the zero-flow pressure Pzf. The inset draws
# Rs and Rm as variable resistors; here each is a constant for one state.


def run(inputs, settings):
    Pa, Pzf, Rs, Rm = inputs["Pa"], inputs["Pzf"], inputs["Rs"], inputs["Rm"]
    Q = (Pa - Pzf) / (Rs + Rm)
    return {"Q": Q, "Pd": Pa - Q * Rs}


def symbolic():
    import sympy as sp
    Pa, Pzf, Rs, Rm = sp.symbols("Pa Pzf Rs Rm", positive=True)
    Q = (Pa - Pzf) / (Rs + Rm)
    return {"Q": Q, "Pd": Pa - Q * Rs}
