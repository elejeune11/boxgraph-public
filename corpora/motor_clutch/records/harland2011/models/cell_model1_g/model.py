# Model 1 (cell_model1_sim) run at a given grad E / E^2 = g and modulus beta: alpha = g beta^2.
# g in 1/(Pa um), beta in Pa, so alpha comes out in Pa/um, the unit model 1 expects.
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))


def _model1():
    spec = importlib.util.spec_from_file_location("_h11_cell_model1_sim",
                                                  os.path.join(_here, "..", "cell_model1_sim", "model.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(inputs, settings):
    ins = {k: v for k, v in inputs.items() if k != "g"}
    ins["alpha"] = inputs["g"] * inputs["beta"] ** 2
    return _model1().run(ins, settings)
