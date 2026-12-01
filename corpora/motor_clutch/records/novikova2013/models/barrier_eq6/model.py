import importlib.util
import os

from scipy.integrate import quad

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "novikova2013_equilibria_eq7", os.path.join(_here, "..", "equilibria_eq7", "model.py"))
_eq = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_eq)


def barrier(Phi, Nt, gamma, phi_c, phi_s):
    Nu, Ns = _eq.roots(Phi, Nt, gamma, phi_c, phi_s)
    if Ns <= 0 or Nu <= 0:
        return 0.0
    val, _ = quad(lambda N: _eq._rhs(N, Phi, Nt, gamma, phi_c, phi_s), Nu, Ns, limit=200)
    return val


def run(inputs, settings):
    return {"dU": barrier(inputs["Phi"], inputs["Nt"], inputs["gamma"], inputs["phi_c"], inputs["phi_s"])}
