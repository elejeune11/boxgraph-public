# Fig. 12 (p. 96): constant current applied to the leakage, capacitive and I_A branches only,
#   I = C dV/dt + gL(V - EL) + gA A^3 B (V - EA),
# started from the rest of that reduced circuit, integrated as in five_branch (Heun, 25 us).
# Output: V at time t after the current is switched on.
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("connor1977_five_branch", Path(__file__).parent.parent / "five_branch" / "model.py")
_fb = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_fb)


def run(inputs, settings):
    p = {"C": inputs["C"], "gNa": 0.0, "gK": 0.0, "gA": inputs["gA"], "gL": inputs["gL"], "ENa": 0.0, "EK": 0.0,
         "EA": inputs["EA"], "EL": inputs["EL"], "MSHFT": 0.0, "HSHFT": 0.0, "NSHFT": 0.0, "phi": 1.0,
         "tn_factor": 1.0}
    t = inputs["t"]
    dt = settings.get("dt", 0.025)
    _, rec = _fb.simulate(p, inputs["I"], dt, t + 2 * dt, record_at=[t])
    return {"V": rec[t]}
