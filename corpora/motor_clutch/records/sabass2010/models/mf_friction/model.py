"""Mean-field steady state, Eqs. 11-13, in the paper's rescaled units.

Time in 1/k-, length in 1/r, force in kappa/r. With eps- = k-/(r<v>) = 1/v* and
eps+ = k+/(r<v>) = k+*/v*:
  p(x, q=1) = p(q=0) k+ exp[eps- (1 - e^{rx})] / <v>                      (Eq. 11)
  p(q=0)    = 1 / (1 + eps+ e^{eps-} Gamma_{eps-}(0))                      (Eq. 12)
  f(<v>)    = kappa p(q=0) k+/<v> int_0^inf x exp[eps- (1 - e^{rx})] dx     (Eq. 13)
Gamma_{eps}(0) is read as the upper incomplete gamma function Gamma(0, eps) = E1(eps),
which is what the normalization (Eq. 2) of Eq. 11 requires. In y = r x,
  f* = f r/kappa = p(q=0) eps+ int_0^inf y exp[eps- (1 - e^y)] dy.
The friction plotted in Figs. 2(a) and 3(a) is the total over N bonds, N f* (Eq. 10).
"""
import math

from scipy import integrate, special


def gamma_term(eps):
    """e^eps Gamma(0, eps) = int_0^inf exp[eps (1 - e^y)] dy."""
    if eps < 500.0:
        return float(special.exp1(eps)) * math.exp(eps)
    val, _ = integrate.quad(lambda y: math.exp(eps * (1.0 - math.exp(y))), 0.0, math.log1p(60.0 / eps),
                            epsabs=0.0, epsrel=1e-11)
    return val


def first_moment(eps):
    """int_0^inf y exp[eps (1 - e^y)] dy, integrated up to where the integrand is below e^-60."""
    ymax = math.log1p(60.0 / eps)
    knee = math.log1p(1.0 / eps)
    a, _ = integrate.quad(lambda y: y * math.exp(eps * (1.0 - math.exp(y))), 0.0, knee, limit=200,
                          epsabs=0.0, epsrel=1e-11)
    b, _ = integrate.quad(lambda y: y * math.exp(eps * (1.0 - math.exp(y))), knee, ymax, limit=200,
                          epsabs=0.0, epsrel=1e-11)
    return a + b


def mean_field(v, kp):
    """(p(q=0), f* per bond) at dimensionless speed v and binding rate kp."""
    em, ep = 1.0 / v, kp / v
    p0 = 1.0 / (1.0 + ep * gamma_term(em))
    f = p0 * ep * first_moment(em)
    return p0, f


def run(inputs, settings):
    p0, f = mean_field(inputs["v"], inputs["kp"])
    return {"f_bond": f, "f_total": inputs["N"] * f, "p0": p0}
