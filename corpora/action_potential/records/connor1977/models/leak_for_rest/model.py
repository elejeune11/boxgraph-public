# E_L that makes a given potential the rest of the membrane (p. 92: "EL has been adjusted so that the
# rest potential is -68 mV"): the leak current balances the other steady-state currents there,
#   EL = V_rest + (I_Na + I_K + I_A)_ss(V_rest) / gL.
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("connor1977_five_branch", Path(__file__).parent.parent / "five_branch" / "model.py")
_fb = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_fb)


def run(inputs, settings):
    p = {k: inputs[k] for k in _fb.PARAMS if k not in ("C", "EL")}
    p["C"], p["EL"] = 1.0, 0.0
    V = inputs["V_rest"]
    c = _fb.currents_ss(V, p)
    return {"EL": V + (c["I_Na"] + c["I_K"] + c["I_A"]) / p["gL"]}
