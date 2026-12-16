# Intuitive formulation of Gupta et al. (2009), Eqs. 16-19, for the shear flexible column: lambda_Ta from
# the linear eigenvector of the Section 5 FE formulation (boundary conditions as printed in Table 9).
import importlib.util
from pathlib import Path

_p = Path(__file__).resolve().parent.parent / "fe_slender" / "model.py"
_s = importlib.util.spec_from_file_location("gupta2009_fe_core", _p)
fe = importlib.util.module_from_spec(_s)
_s.loader.exec_module(fe)


def run(inputs, settings):
    return fe.intuitive_run(inputs, settings, shear=(inputs["kappa"], inputs["nu"]), beta=inputs["beta"])
