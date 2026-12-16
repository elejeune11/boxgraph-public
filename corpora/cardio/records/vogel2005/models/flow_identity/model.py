# The in vitro claim of Fig. 2C: the flow MCE gives is the pump flow.


def run(inputs, settings):
    return {"Q": inputs["Qpump"]}


def symbolic():
    import sympy as sp
    return {"Q": sp.Symbol("Qpump")}
