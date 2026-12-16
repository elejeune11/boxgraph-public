# Eq. 16 with the log(J) term of Eq. 6 read as -mu log(J) (variant of exact_bifurcation): the critical
# (global-minimum over kh in [0, oo)) state. Solver: exact_bifurcation/model.py.
import importlib.util
import pathlib

_path = pathlib.Path(__file__).resolve().parent.parent / "exact_bifurcation" / "model.py"
_spec = importlib.util.spec_from_file_location("shen2024_exact_bifurcation", _path)
_core = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_core)


def run(inputs, settings):
    s = _core.corrected_setup(_core.settings_of(settings), inputs)
    return _core.outputs_global(inputs["mu_ratio"], inputs["rg"], inputs["nu"], s)
