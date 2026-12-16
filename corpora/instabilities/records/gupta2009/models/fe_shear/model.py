# Rigorous FE formulation of Gupta et al. (2009) for shear flexible columns, Section 5, Eqs. 20-25,
# boundary conditions as printed in Table 9; bR, cR of Eq. 26 by least squares over a_r_fit.
import importlib.util
from pathlib import Path

_p = Path(__file__).resolve().parent.parent / "fe_slender" / "model.py"
_s = importlib.util.spec_from_file_location("gupta2009_fe_core", _p)
fe = importlib.util.module_from_spec(_s)
_s.loader.exec_module(fe)


def run(inputs, settings):
    return fe.shear_run(inputs, settings)
