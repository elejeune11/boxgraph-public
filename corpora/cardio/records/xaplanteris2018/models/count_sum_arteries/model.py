def run(inputs, settings):
    return {"N": inputs["lad"] + inputs["lcx"] + inputs["ramus"] + inputs["rca"] + inputs["svg"]}


def symbolic():
    import sympy as sp
    lad, lcx, ramus, rca, svg = sp.symbols("lad lcx ramus rca svg", positive=True)
    return {"N": lad + lcx + ramus + rca + svg}
