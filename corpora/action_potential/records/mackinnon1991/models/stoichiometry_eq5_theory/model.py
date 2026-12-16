"""Right-hand side of Eq. 5, n - ln(1 - R/U_mix)/ln(f_mut), with R and U_mix from Eq. 3
as parametrised in the Fig. 3a legend (R over i = n-2 and n-1)."""

import importlib.util
import math
import pathlib

_path = pathlib.Path(__file__).resolve().parent.parent / "mixture_eq3_fig3" / "model.py"
_spec = importlib.util.spec_from_file_location("mackinnon1991_mixture_eq3_fig3", _path)
_eq3 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_eq3)


def run(inputs, settings):
    n = int(round(inputs["n"]))
    fm = inputs["fmut"]
    U, R = _eq3.parts(n, fm, inputs["Kn"], inputs["Kn1"], inputs["Kn2"], inputs["T"])
    return {"n_est": n - math.log(1.0 - R / U) / math.log(fm)}
