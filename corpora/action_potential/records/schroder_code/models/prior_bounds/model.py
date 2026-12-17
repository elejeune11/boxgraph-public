# Adapter (our code): the uniform prior bounds of parameter i (1..7, the code's flattened theta order:
# l1 c_1, l2 c_1, q c_1, sin c_1, sin c_2, n1 c_1, n2 c_1), as the released additivemodel holds them
# (model_specs.py node_prior_bounds, which node_priors lines 73-107 draw from).
import importlib.util
import os

_P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "additive_prior", "model.py")
_spec = importlib.util.spec_from_file_location("schroder_code_additive_prior", _P)
_base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_base)


def run(inputs, settings):
    b = _base.load_specs().additivemodel.node_prior_bounds
    i = int(round(inputs["i"])) - 1
    return {"lo": float(b[0, i]), "hi": float(b[1, i])}
