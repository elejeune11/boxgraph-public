# The gating current of the 16-state model per unit area: the share of the total charge moved per unit time, times Qmax.
# From the steady state at V0, through the prepulse, to the step.
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "sequential_currents_model", Path(__file__).resolve().parent.parent / "sequential_currents" / "model.py")
_C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_C)

E_PER_UM2_MS = 1.602176634e-19 * 1e6 / 1e-8 / 1e-3      # 1 e/(um^2 ms) in uA/cm^2


def run(inputs, settings):
    P = _C._S.params(inputs)
    s = _C.step_from(P, inputs["T"], inputs["V0"], inputs["V_pre"], inputs["t_pre"], inputs["V"])
    return {"I_g": inputs["Q_max"] * E_PER_UM2_MS * float(s.gating_current(inputs["t"])[0]) / float(P[0].sum())}
