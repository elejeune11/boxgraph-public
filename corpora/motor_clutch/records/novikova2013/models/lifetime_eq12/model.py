import importlib.util
import math
import os

import numpy as np

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "novikova2013_equilibria_eq7", os.path.join(_here, "..", "equilibria_eq7", "model.py"))
_eq = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_eq)


def log_rates(Phi, Nt, gamma, phi_c, phi_s):
    i = np.arange(1, Nt + 1, dtype=float)
    x = Phi / i
    lr = np.log(i) + np.logaddexp(-(x - phi_c), x - phi_s)      # log r(i) = log(i k_u^cb(Phi/i))
    with np.errstate(divide="ignore"):
        lg = np.log(gamma * (Nt - i))                             # log g(i); g(Nt) = 0
    return lr, lg


def lifetime(Phi, Nt, gamma, phi_c, phi_s):
    """Eq. 12 in units of 1/k0; the upper limit Ns is the stable root of Eq. 6, rounded to
    the nearest integer (at least 1)."""
    Nt = int(round(Nt))
    _, Ns = _eq.roots(Phi, Nt, gamma, phi_c, phi_s)
    n_s = max(1, int(round(Ns)))
    lr, lg = log_rates(Phi, Nt, gamma, phi_c, phi_s)
    step = lg - lr                                               # log g(k)/r(k), k = 1..Nt
    logs = []
    for i in range(1, n_s + 1):
        # j = i: 1/r(i); j > i: 1/r(j) prod_{k=i}^{j-1} g(k)/r(k)
        cum = np.cumsum(step[i - 1:Nt - 1])                      # k = i .. j-1 for j = i+1 .. Nt
        terms = np.concatenate(([-lr[i - 1]], -lr[i:Nt] + cum))
        m = terms.max()
        logs.append(m + math.log(np.exp(terms - m).sum()))
    logs = np.array(logs)
    m = logs.max()
    return math.exp(m + math.log(np.exp(logs - m).sum()))


def run(inputs, settings):
    tau = lifetime(inputs["Phi"], inputs["Nt"], inputs["gamma"], inputs["phi_c"], inputs["phi_s"])
    return {"tau": tau / inputs["k0"]}
