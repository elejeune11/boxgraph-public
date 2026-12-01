# FA <0.25 um2 (nascent) are those <0.1 um2 plus those 0.1-0.25 um2; the mean of a sum is the sum
# of the means. Units: percent.


def run(inputs, settings):
    return {"nascent": inputs["c1"] + inputs["c2"]}


def symbolic():
    import sympy as sp
    c1, c2 = sp.symbols("c1 c2", real=True)
    return {"nascent": c1 + c2}
