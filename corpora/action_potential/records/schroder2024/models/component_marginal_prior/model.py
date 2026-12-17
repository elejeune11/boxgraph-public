# Marginal prior of component k from a plotted model prior: the sum of component_marginal.
import importlib.util
import os

_P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "component_marginal", "model.py")
_spec = importlib.util.spec_from_file_location("component_marginal_model", _P)
_base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_base)


def run(inputs, settings):
    return {"p": _base.marginal(inputs["dist"], inputs["k"])}
