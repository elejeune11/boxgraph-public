# Fig. 5: g_f(kh_f), the smallest film growth factor at which the determinant of Eq. 16 vanishes
# at a given kh_f, with -mu log(J) in Eq. 6. Solver: exact_bifurcation/model.py (critical_gf_at).
import importlib.util
import pathlib

_path = pathlib.Path(__file__).resolve().parent.parent / "exact_bifurcation" / "model.py"
_spec = importlib.util.spec_from_file_location("shen2024_exact_bifurcation", _path)
_core = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_core)


def run(inputs, settings):
    s = _core.corrected_setup(_core.settings_of(settings), inputs)
    kh = inputs["kh"]
    if kh <= 0:
        return {"gf": None}
    return {"gf": _core.critical_gf_at(kh, inputs["mu_ratio"], inputs["rg"], inputs["nu"], s)}
