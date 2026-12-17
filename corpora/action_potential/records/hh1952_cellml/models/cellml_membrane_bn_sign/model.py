# Variant of cellml_membrane (the file's own protocol) with one correction: beta_n =
# bn_a exp(-(V + bn_v)/bn_s), the minus sign that hodgkin_huxley_1952.cellml lines 446-454 lack.
# Everything else is loaded unchanged.
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("cellml_core", Path(__file__).parent.parent / "cellml_membrane" / "model.py")
core = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(core)


def run(inputs, settings):
    return core.run_with(inputs, settings, -1.0)
