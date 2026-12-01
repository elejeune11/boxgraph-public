# Eq. 10: the traction of Eq. 7 (two-pathway catch bond) times the engaged fraction Pe = 1/(1 + kuA/(kbA A)).
import importlib.util
import os

_HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "li2010_traction_twopath", os.path.join(_HERE, "..", "traction_twopath", "model.py"))
T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T)


def run(inputs, settings):
    i = dict(inputs)
    ratio = i.pop("ratio")
    F = T.run(i, settings)["F"]
    return {"F": F / (1.0 + ratio)}
