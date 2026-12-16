# Qnorm = Q / FFR: FFR is the measured hyperemic flow as a fraction of the flow with a normal epicardial artery.


def run(inputs, settings):
    if inputs["FFR"] == 0:
        return {"Qnorm": None}
    return {"Qnorm": inputs["Q"] / inputs["FFR"]}


def symbolic():
    import sympy as sp
    Q, FFR = sp.symbols("Q FFR", positive=True)
    return {"Qnorm": Q / FFR}
