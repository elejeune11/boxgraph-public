# (c_i, d_i) = (c_e, d_e) + (c_e_span, d_e_span) r_i^2 for an excitatory cell of the network (p. 3);
# the paper says r = 0 is the RS cell and r = 1 the CH cell. c in mV.


def run(inputs, settings):
    r2 = inputs["r"] ** 2
    return {"c": inputs["c_e"] + inputs["c_e_span"] * r2,
            "d": inputs["d_e"] + inputs["d_e_span"] * r2}


def symbolic():
    import sympy as sp
    c_e, c_e_span, d_e, d_e_span, r = sp.symbols("c_e c_e_span d_e d_e_span r", real=True)
    return {"c": c_e + c_e_span * r**2, "d": d_e + d_e_span * r**2}
