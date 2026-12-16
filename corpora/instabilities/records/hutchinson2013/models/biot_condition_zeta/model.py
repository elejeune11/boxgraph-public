# Helper for relating this paper's Biot condition (p. 5) to Biot (1963): the root r_Biot of
# 1 + r + 3 r^2 - r^3 = 0 (model biot_condition, loaded below), written in Biot's load parameter
# zeta = P/(2 mu). For a neo-Hookean solid pre-stretched (lambda1, lambda2) in the plane of the
# wrinkles, P = mu_S (lambda2^2 - lambda1^2) and mu = mu_S (lambda1^2 + lambda2^2)/2, so with
# r = lambda2/lambda1 (p. 4) zeta = (r^2 - 1)/(r^2 + 1), whatever lambda3.
import importlib.util
from pathlib import Path


def condition_model():
    p = Path(__file__).resolve().parent.parent / "biot_condition" / "model.py"
    spec = importlib.util.spec_from_file_location("hutchinson2013_biot_condition", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(inputs, settings):
    r = condition_model().run({}, {})["r_biot"]
    return {"zeta": (r * r - 1.0) / (r * r + 1.0)}
