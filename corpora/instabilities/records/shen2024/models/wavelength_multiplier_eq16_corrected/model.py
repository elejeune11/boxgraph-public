# Fig. 4, column 3: the reciprocal relative wavelength multiplier 1/L_bar_cr = L_crw,0 / L_crw from
# Eq. 16 (-mu log(J) in Eq. 6), L_crw,0 the critical wavelength at g_s/g_f = 0. Both from the
# critical (global-minimum) state; a Biot mode (infinite wavelength) gives 0, as plotted.
# Solver: exact_bifurcation/model.py.
import importlib.util
import pathlib

_path = pathlib.Path(__file__).resolve().parent.parent / "exact_bifurcation" / "model.py"
_spec = importlib.util.spec_from_file_location("shen2024_exact_bifurcation", _path)
_core = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_core)


def run(inputs, settings):
    s = _core.corrected_setup(_core.settings_of(settings), inputs)
    mr, nu = inputs["mu_ratio"], inputs["nu"]
    _, kh0 = _core.critical(mr, 0.0, nu, s)
    g, kh = _core.critical(mr, inputs["rg"], nu, s)
    if g is None or not kh0:
        return {"inv": None}
    return {"inv": kh / kh0}  # L_crw,0 / L_crw = kh / kh_0; kh = 0 (Biot) gives 0
