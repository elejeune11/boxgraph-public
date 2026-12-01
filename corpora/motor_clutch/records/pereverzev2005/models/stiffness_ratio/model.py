# k^m_s / k^c_s


def run(inputs, settings):
    return {"ratio": inputs["ksm"] / inputs["ksc"]}


def symbolic():
    import sympy as sp
    ksm, ksc = sp.symbols("ksm ksc", positive=True)
    return {"ratio": ksm / ksc}
