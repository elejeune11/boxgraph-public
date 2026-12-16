# If Y = exp(beta) ~ Exp(lam), then beta = log Y has mean -gamma - ln(lam) (gamma: Euler-Mascheroni
# constant) and variance pi^2/6, independent of lam. The paper says the Gaussian prior on beta
# "approximately corresponds" to this; matching mean and variance is the reading taken here.
import math

EULER_GAMMA = 0.5772156649015329


def run(inputs, settings):
    return {"mean": -EULER_GAMMA - math.log(inputs["lam"]), "variance": math.pi ** 2 / 6}


def symbolic():
    import sympy as sp
    lam = sp.symbols("lam", positive=True)
    return {"mean": -sp.EulerGamma - sp.log(lam), "variance": sp.pi ** 2 / 6 + 0 * lam}
