# Deflected shape of Fig. 2 of Gupta et al. (2009): the FE buckling eigenvector of Section 2.1 (step (i),
# the linear eigenvector of Eqs. 1-13), scaled so that its largest |w|/r equals the plotted maximum a/r.
# Lateral deflection w/r at the axial position xi = x/L. Uses the fe_slender code unchanged.
import importlib.util
from pathlib import Path

import numpy as np

_p = Path(__file__).resolve().parent.parent / "fe_slender" / "model.py"
_s = importlib.util.spec_from_file_location("gupta2009_fe_core", _p)
fe = importlib.util.module_from_spec(_s)
_s.loader.exec_module(fe)


def _w_at(mesh, d, xi):
    e = min(int(xi / mesh.h), mesh.n_el - 1)
    s = xi / mesh.h - e
    return float(mesh.basis("w", s)[0] @ d[mesh.elem_dofs("w", e)])


def run(inputs, settings):
    n_el = int(round(inputs["N"]))
    _, d, mesh, _, r = fe.linear(settings["bc"], n_el, 100.0, settings.get("u_variation", "cubic"))
    grid = np.linspace(0.0, 1.0, 20 * n_el + 1)
    ws = np.array([_w_at(mesh, d, x) for x in grid])
    j = int(np.argmax(np.abs(ws)))
    scale = inputs["a_max"] / ws[j]  # largest deflection = a/r, positive
    return {"w_r": _w_at(mesh, d, inputs["xi"]) * scale}
