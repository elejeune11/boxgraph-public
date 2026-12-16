# The modulus ratio mu_f/mu_s at which the critical wavelength L_crw/h_f of Eq. 16 is least
# (Sec. 3.1), by golden-section search in log(mu_f/mu_s). Eq. 6 as printed.
import importlib.util
import pathlib

_path = pathlib.Path(__file__).resolve().parent.parent / "exact_bifurcation" / "model.py"
_spec = importlib.util.spec_from_file_location("shen2024_exact_bifurcation", _path)
_core = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_core)


def run(inputs, settings):
    s = _core.printed_setup(_core.settings_of(settings), inputs)
    return {"mu_ratio": _core.wavelength_minimum(inputs["rg"], inputs["nu"], s)}
