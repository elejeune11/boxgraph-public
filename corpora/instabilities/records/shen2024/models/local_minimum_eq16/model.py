# The local minimum of g_f(kh_f) at kh_f != 0 of Eq. 16 (Fig. 5, Table 2), Eq. 6 as printed.
# Solver: exact_bifurcation/model.py. width = n_w L_crw / h_f, with L_crw = 2 pi h_f / (kh_f).
import importlib.util
import pathlib

_path = pathlib.Path(__file__).resolve().parent.parent / "exact_bifurcation" / "model.py"
_spec = importlib.util.spec_from_file_location("shen2024_exact_bifurcation", _path)
_core = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_core)


def run(inputs, settings):
    s = _core.printed_setup(_core.settings_of(settings), inputs)
    return _core.outputs_local(inputs["mu_ratio"], inputs["rg"], inputs["nu"], inputs["n_w"], s)
