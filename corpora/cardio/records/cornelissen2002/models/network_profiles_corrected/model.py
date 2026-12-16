# Variant of network_profiles with the corrections of coronary_network_corrected (see model.yaml).
import importlib.util
from pathlib import Path

_here = Path(__file__).resolve().parent.parent


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_prof = _load("cornelissen2002_network_profiles", _here / "network_profiles" / "model.py")
_var = _load("cornelissen2002_coronary_network_corrected", _here / "coronary_network_corrected" / "model.py")


def run(inputs, settings):
    return _prof.profiles(inputs, settings, _var.OPTS)
