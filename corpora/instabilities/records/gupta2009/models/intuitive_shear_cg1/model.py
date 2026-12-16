# Variant of intuitive_shear: Table 9 with theta(0) = 0 added to the C-G1 boundary conditions.
import importlib.util
from pathlib import Path

_p = Path(__file__).resolve().parent.parent / "fe_slender" / "model.py"
_s = importlib.util.spec_from_file_location("gupta2009_fe_core", _p)
fe = importlib.util.module_from_spec(_s)
_s.loader.exec_module(fe)

TABLE = dict(fe.BC_SHEAR)
TABLE["C-G1"] = [("w", 0), ("dw", 0), ("t", 0)]


def run(inputs, settings):
    return fe.intuitive_run(inputs, settings, shear=(inputs["kappa"], inputs["nu"]), beta=inputs["beta"],
                            table=TABLE)
