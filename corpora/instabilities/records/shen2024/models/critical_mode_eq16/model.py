# Labels from Eq. 16 (Fig. 5): the critical mode is the Biot mode when g_f at kh_f = 0 (the substrate's
# surface instability, g_s = r_g g_f) is below the local minimum at kh_f != 0 or there is no such
# minimum, and sinusoidal wrinkling otherwise (the paper's own rule, Sec. 2.2). Eq. 6 as printed.
import importlib.util
import pathlib

_path = pathlib.Path(__file__).resolve().parent.parent / "exact_bifurcation" / "model.py"
_spec = importlib.util.spec_from_file_location("shen2024_exact_bifurcation", _path)
_core = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_core)


def run(inputs, settings):
    s = _core.printed_setup(_core.settings_of(settings), inputs)
    return _core.mode_labels(inputs["mu_ratio"], inputs["rg"], inputs["nu"], s)
