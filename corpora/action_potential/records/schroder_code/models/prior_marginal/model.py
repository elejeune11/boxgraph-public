# Adapter (our code): marginal prior probability that a model contains component k (1..6 = l1, l2, q,
# sin, n1, n2), summed over the exact prior of the released code (models/additive_prior).
import importlib.util
import os

_P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "additive_prior", "model.py")
_spec = importlib.util.spec_from_file_location("schroder_code_additive_prior", _P)
_base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_base)


def run(inputs, settings):
    node = _base.TOKENS[_base.COMPONENTS[int(round(inputs["k"])) - 1]]
    return {"p": sum(p for m, p in _base.exact_prior().items() if node in m)}
