# The modulus ratio of least critical wavelength, with -mu log(J) in Eq. 6 (variant).
import importlib.util
import pathlib

_path = pathlib.Path(__file__).resolve().parent.parent / "exact_bifurcation" / "model.py"
_spec = importlib.util.spec_from_file_location("shen2024_exact_bifurcation", _path)
_core = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_core)


def run(inputs, settings):
    s = _core.corrected_setup(_core.settings_of(settings), inputs)
    return {"mu_ratio": _core.wavelength_minimum(inputs["rg"], inputs["nu"], s)}
