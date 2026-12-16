# Rate estimators of the C-O-I scheme, Fig. 4B legend (Fig. 3C legend for kappa).
# Durations in ms, rates in 1/s.


def run(inputs, settings):
    to, nb, tc, tib = inputs["to"], inputs["nb"], inputs["tc"], inputs["tib"]
    return {
        "delta": 1e3 / tc,
        "gamma": 1e3 * (nb - 1.0) / (nb * to),
        "kappa": 1e3 / (nb * to),
        "lam": 1e3 / tib,
    }


def symbolic():
    import sympy as sp

    to, nb, tc, tib = sp.symbols("to nb tc tib", positive=True)
    return {"delta": 1000 / tc, "gamma": 1000 * (nb - 1) / (nb * to), "kappa": 1000 / (nb * to), "lam": 1000 / tib}
