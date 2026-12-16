# Slow DIC gs(V) of the Connor-Stevens model with ICa, as a function of membrane potential (Fig. 3A Right,
# Fig. 3B Left). The computation is cs_dic_slow's (two timescales of ref. 18, tau_f = tau_mNa,
# tau_s = tau_mKd), evaluated at any V instead of at the threshold Vth only.
# Units: mV, mS/cm^2.
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("drion2015_cs_dic_slow_for_v", Path(__file__).parent.parent / "cs_dic_slow" / "model.py")
_cs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_cs)


def run(inputs, settings):
    return {"gs": _cs.gs(inputs["V"], inputs)}
