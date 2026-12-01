def run(inputs, settings):
    return {"K": inputs["t_unbend"] / inputs["t_bend"]}


def symbolic():
    import sympy as sp
    tu, tb = sp.symbols("t_unbend t_bend", positive=True)
    return {"K": tu / tb}
