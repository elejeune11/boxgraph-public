# Starting from a population of only the target model, each particle is kept with
# probability alpha and otherwise replaced by a uniformly drawn candidate (1 in n of
# which is the target).


def run(inputs, settings):
    a = inputs["alpha"]
    return {"share": a + (1.0 - a) / inputs["n_cand"]}


def symbolic():
    import sympy as sp
    alpha, n_cand = sp.symbols("alpha n_cand", positive=True)
    return {"share": alpha + (1 - alpha) / n_cand}
