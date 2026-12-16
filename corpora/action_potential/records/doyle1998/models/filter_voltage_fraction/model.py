# The voltage not dropped between the cytoplasm and the internal TEA site (base of the filter)
# is taken to drop across the selectivity filter.


def run(inputs, settings):
    return {"f_filter": 100.0 - inputs["delta"]}


def symbolic():
    import sympy as sp
    delta = sp.symbols("delta", positive=True)
    return {"f_filter": 100 - delta}
