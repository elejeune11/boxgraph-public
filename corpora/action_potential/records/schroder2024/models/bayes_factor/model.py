# Bayes factor from model posteriors and model priors (p. 6): B12 = p(M1|xo)/p(M2|xo) * p(M2)/p(M1).


def run(inputs, settings):
    return {"B": inputs["post1"] / inputs["post2"] * inputs["prior2"] / inputs["prior1"]}


def symbolic():
    import sympy as sp
    post1, post2, prior1, prior2 = sp.symbols("post1 post2 prior1 prior2", positive=True)
    return {"B": post1 / post2 * prior2 / prior1}
