# Eq. 26 of Gupta et al. (2009): bR and cR by least squares over the converged FE solutions
# (fe_slender, Section 2.1) at the central deflection ratios of the setting a_r_fit.
import importlib.util
from pathlib import Path

_p = Path(__file__).resolve().parent.parent / "fe_slender" / "model.py"
_s = importlib.util.spec_from_file_location("gupta2009_fe_core", _p)
fe = importlib.util.module_from_spec(_s)
_s.loader.exec_module(fe)


def run(inputs, settings):
    fit = fe.fit_b(settings["bc"], int(round(inputs["N"])), settings["a_r_fit"],
                   settings.get("u_variation", "cubic"), **fe.iter_kw(settings))
    if fit is None:
        return {"bR": None, "cR": None, "lamL": None}
    return fit
