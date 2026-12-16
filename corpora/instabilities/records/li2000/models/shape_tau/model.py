# Buckled configuration W(xi) of the rod at a given temperature tau (Fig. 2): the boundary value
# problem of Eqs. (8)-(12) solved by the shooting solver of postbuckling_ss (tau-controlled
# mode), W read from its dense solution on [0, 1/2] and mirrored, W(xi) = W(1 - xi), on [1/2, 1]
# (the problem is posed on the half rod by symmetry, Eq. 12). Setting `support`: 0 for the simply
# supported rod (m = 0), 1 for the clamped rod (beta = 0).
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "li2000_postbuckling_ss", Path(__file__).resolve().parent.parent / "postbuckling_ss" / "model.py")
_core = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_core)


def run(inputs, settings):
    mode = "cl_tau" if int(settings.get("support", 0)) == 1 else "ss_tau"
    r = _core.solve(mode, inputs["lam"], inputs["tau"], rtol=settings.get("rtol", 1e-10),
                    n_cont=int(settings.get("n_cont", 10)))
    xi = inputs["xi"]
    if not 0.0 <= xi <= 1.0:
        raise ValueError("xi outside [0, 1]")
    xh = xi if xi <= 0.5 else 1.0 - xi
    return {"W": float(r["sol"].sol(xh)[2])}
