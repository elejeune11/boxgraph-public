# The Fig. 7 scheme is the Fig. 17 scheme without electrostatic interaction (eta = 0).
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "colemoore_fig17_model", Path(__file__).resolve().parent.parent / "colemoore_fig17" / "model.py")
_K = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_K)


def run(inputs, settings):
    return {"D": _K.relative_delay(inputs, 0.0, settings["bisection_steps"])}
