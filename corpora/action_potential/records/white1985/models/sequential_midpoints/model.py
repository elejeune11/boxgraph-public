# Both curves rise monotonically with V, so each midpoint is found by bisection.
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "sequential_steady_state_model", Path(__file__).resolve().parent.parent / "sequential_steady_state" / "model.py")
_S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_S)

def run(inputs, settings):
    P, T = _S.params(inputs), inputs["T"]
    total = float(P[0].sum())

    def cross(f):
        lo, hi = -300.0, 300.0
        for _ in range(int(settings["bisection_steps"])):
            mid = 0.5 * (lo + hi)
            if f(_S.equilibrium(P, mid, T)) < 0.5:
                lo = mid
            else:
                hi = mid
        return 0.5 * (lo + hi)

    Vf = cross(lambda p: float(p[-1]))
    VQ = cross(lambda p: _S.charge_moved(P, p) / total)
    return {"V_f": Vf, "V_Q": VQ, "dV": Vf - VQ}
