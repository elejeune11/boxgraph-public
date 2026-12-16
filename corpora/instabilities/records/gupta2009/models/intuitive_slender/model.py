# Intuitive formulation of Gupta et al. (2009), Section 4, Eqs. 16-19, slender column:
# lambda_Ta from the FE linear eigenvector (Eq. 16), lambda_NL/lambda_L = 1 + lambda_Ta/lambda_L = 1 + bI (a/r)^2.
import importlib.util
from pathlib import Path

_p = Path(__file__).resolve().parent.parent / "fe_slender" / "model.py"
_s = importlib.util.spec_from_file_location("gupta2009_fe_core", _p)
fe = importlib.util.module_from_spec(_s)
_s.loader.exec_module(fe)


def run(inputs, settings):
    return fe.intuitive_run(inputs, settings)
