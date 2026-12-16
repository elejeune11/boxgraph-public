def run(inputs, settings):
    # mmHg / (cm/s) = mmHg*s/cm
    return {"hMRv": inputs["Pd_hyper"] / inputs["APV_hyper"]}


def symbolic():
    import sympy as sp
    Pd_hyper, APV_hyper = sp.symbols("Pd_hyper APV_hyper", positive=True)
    return {"hMRv": Pd_hyper / APV_hyper}
