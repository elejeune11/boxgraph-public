# Sodium current at time t after the potential is stepped from V0 (m and h steady) to V and held there:
# eqns. (17) and (18) for m and h, (14) for g_Na, (3) for I_Na. V, V0, VNa in mV are displacements from
# rest, depolarization negative; I_Na is inward positive (p. 505). The rates are those of hh_rates_at_t.
import importlib.util
import math
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "hodgkin1952d_hh_rates_at_t", Path(__file__).parent.parent / "hh_rates_at_t" / "model.py")
_rates = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_rates)


def run(inputs, settings):
    p = inputs
    r0 = _rates.run({"V": p["V0"], "T": p["T"], "Q10": p["Q10"]}, {})
    r = _rates.run({"V": p["V"], "T": p["T"], "Q10": p["Q10"]}, {})
    m = r["m_inf"] - (r["m_inf"] - r0["m_inf"]) * math.exp(-p["t"] / r["tau_m"])
    h = r["h_inf"] - (r["h_inf"] - r0["h_inf"]) * math.exp(-p["t"] / r["tau_h"])
    return {"INa": p["gNa"] * m ** 3 * h * (p["V"] - p["VNa"])}  # mS/cm2 * mV = uA/cm2
