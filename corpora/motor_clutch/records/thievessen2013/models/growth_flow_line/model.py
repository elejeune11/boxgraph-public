# The regression line printed in each panel of Fig. 8 E: y = a x + b. Units: a dimensionless,
# b, v and g in um/min. A least-squares line passes through the means of its data, so at the mean
# flow of a set of FA it gives that set's mean growth rate.


def run(inputs, settings):
    return {"g": inputs["a"] * inputs["v"] + inputs["b"]}


def symbolic():
    import sympy as sp
    a, b, v = sp.symbols("a b v", real=True)
    return {"g": a * v + b}
