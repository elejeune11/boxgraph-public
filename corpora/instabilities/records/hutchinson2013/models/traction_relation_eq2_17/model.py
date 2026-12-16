# Normalized nonlinear traction-displacement relation (2.17), case 1 (T1 = 0), as printed on p. 6:
#   U2(0)/l = Y - K Y^2,  Y = T2(0)/(2 pi mu_S/(D22 lambda3)),
# with K of model substrate_K_eq2_17 (case 1, printed expression). Fig. 4 plots Y against U2(0)/l,
# so for a given U2(0)/l the relation is solved for Y on the branch through the origin:
#   Y = (1 - sqrt(1 - 4 K U))/(2 K)   (Y = U when K = 0); no real root when 1 - 4 K U < 0.
import importlib.util
import math
from pathlib import Path


def _load(name, label):
    p = Path(__file__).resolve().parent.parent / name / "model.py"
    spec = importlib.util.spec_from_file_location(label, p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def traction(K, U):
    if abs(K) < 1e-14:
        return U
    disc = 1 - 4 * K * U
    if disc < 0:
        return None
    return (1 - math.sqrt(disc)) / (2 * K)


def run(inputs, settings):
    K = _load("substrate_K_eq2_17", "hutchinson2013_K_printed").run({"r": inputs["r"]}, settings)["K_case1"]
    return {"T": traction(K, float(inputs["U"]))}
