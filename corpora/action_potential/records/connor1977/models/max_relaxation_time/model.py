# The largest of the model's relaxation times (tau_m, tau_h, tau_n, tau_A, tau_B of the Appendix) over a
# range of membrane voltage, for the Discussion's statement that the conductances "have relaxation times
# of less than 5 ms" (p. 97). The voltage range and step are settings (the paper gives no range).
# Vm in mV, times in ms.
import importlib.util
from pathlib import Path


def _load(name):
    spec = importlib.util.spec_from_file_location(f"connor1977_{name}", Path(__file__).parent.parent / name / "model.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_hh = _load("hh_gates_shifted")
_ia = _load("ia_gates")


def run(inputs, settings):
    v_min, v_max, step = settings["V_min"], settings["V_max"], settings["V_step"]
    n = int(round((v_max - v_min) / step))
    best = 0.0
    for k in range(n + 1):
        V = v_min + k * step
        g = _hh.gates(V, inputs["MSHFT"], inputs["HSHFT"], inputs["NSHFT"], inputs["phi"], inputs["tn_factor"])
        a = _ia.ia(V, inputs["tB_factor"])
        best = max(best, g["tau_m"], g["tau_h"], g["tau_n"], a["tau_A"], a["tau_B"])
    return {"tau_max": best}
