# Variant of cellml_rates (our port of hodgkin_huxley_1952.cellml) with one correction: beta_n =
# bn_a exp(-(V + bn_v)/bn_s), the minus sign the file's lines 446-454 lack. Everything else is loaded
# unchanged from cellml_rates.
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("cellml_rates_core", Path(__file__).parent.parent / "cellml_rates" / "model.py")
core = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(core)


def run(inputs, settings):
    return core.evaluate(inputs, -1.0)
