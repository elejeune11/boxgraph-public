# "the outward current in B should be only 1/N of the inward current in A":
# N = -1/ratio, where ratio = (I'Na)choline/(INa)sea water (negative: opposite direction).


def run(inputs, settings):
    return {"N": -1.0 / inputs["ratio"]}


def symbolic():
    import sympy as sp
    ratio = sp.symbols("ratio", real=True)
    return {"N": -1 / ratio}
