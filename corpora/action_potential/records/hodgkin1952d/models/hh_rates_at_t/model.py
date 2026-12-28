# The rate constants of hh_rates (stated for 6.3 degC, p. 519) at another temperature: every alpha and
# beta is multiplied by phi = Q10^((T - 6.3)/10) (p. 523, "correct for a Q10 of 3"). The steady states
# do not change and the time constants are divided by phi. At 6.3 degC this is hh_rates. The 6.3 is part of
# the expressions, as their other constants are, so it is written here and is not an input.
import importlib.util
from pathlib import Path


def _load(name):
    spec = importlib.util.spec_from_file_location(f"hodgkin1952d_{name}", Path(__file__).parent.parent / name / "model.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_rates, _q10 = _load("hh_rates"), _load("q10_factor")
T_REF = 6.3


def _scale(rates, phi):
    return {k: v * phi if k.startswith(("alpha", "beta")) else v / phi if k.startswith("tau") else v
            for k, v in rates.items()}


def run(inputs, settings):
    return _scale(_rates.run(inputs, settings), _q10.run({**inputs, "T_ref": T_REF}, settings)["phi"])


def symbolic():
    import sympy as sp
    phi = _q10.symbolic()["phi"].subs(sp.Symbol("T_ref", positive=True), sp.Rational(63, 10))
    return _scale(_rates.symbolic(), phi)
