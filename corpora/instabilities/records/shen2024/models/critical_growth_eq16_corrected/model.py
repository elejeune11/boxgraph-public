# Eq. 16 with -mu log(J) in Eq. 6 (as exact_bifurcation_corrected): the critical film growth
# factor g_f itself (global minimum over kh in [0, oo): the local minimum or the Biot mode), the
# horizontal coordinate of the flat-region boundary in Figs. 7(a) and 8. Solver:
# exact_bifurcation/model.py.
import importlib.util
import pathlib

_path = pathlib.Path(__file__).resolve().parent.parent / "exact_bifurcation" / "model.py"
_spec = importlib.util.spec_from_file_location("shen2024_exact_bifurcation", _path)
_core = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_core)


def run(inputs, settings):
    s = _core.corrected_setup(_core.settings_of(settings), inputs)
    gf, _ = _core.critical(inputs["mu_ratio"], inputs["rg"], inputs["nu"], s)
    return {"gf": gf}
