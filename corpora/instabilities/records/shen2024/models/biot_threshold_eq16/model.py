# Biot threshold growth ratio (Sec. 3.2): r_g at which the local minimum of Eq. 16 at kh_f != 0
# equals the Biot value at kh_f = 0. Eq. 6 as printed. Solver: exact_bifurcation/model.py.
import importlib.util
import pathlib

_path = pathlib.Path(__file__).resolve().parent.parent / "exact_bifurcation" / "model.py"
_spec = importlib.util.spec_from_file_location("shen2024_exact_bifurcation", _path)
_core = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_core)


def run(inputs, settings):
    s = _core.printed_setup(_core.settings_of(settings), inputs)
    return {"rg": _core.biot_threshold(inputs["mu_ratio"], inputs["nu"], s)}
