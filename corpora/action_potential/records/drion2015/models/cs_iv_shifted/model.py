# Steady-state IV curve of the Connor-Stevens model with ICa (Fig. 2B; Methods, p. 8: "the membrane equation
# with all variables set at their steady-state values"), shifted vertically as the Methods say ("shifted
# vertically to achieve similar resting potentials"):
#   I_ss(V) = gNa m_oo^3 h_oo (V - VNa) + gKd n_oo^4 (V - VK) + gA A_oo^3 B_oo (V - VK)
#             + gCa mCa,oo^2 (V - VCa) + gleak (V - Vleak)
#   I(V) = I_ss(V) - I_ss(V_rest)      (every curve then rests at V_rest; V_rest is not printed: added)
# Gating functions of ref. 3 (from cs_dic_slow). Units: mV, mS/cm^2, uA/cm^2.
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("drion2015_cs_dic_slow_for_iv", Path(__file__).parent.parent / "cs_dic_slow" / "model.py")
_cs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_cs)


def i_ss(V, p):
    g, a = _cs.hh(V, p), _cs.ia(V)
    return (p["gNa"] * g["m_inf"] ** 3 * g["h_inf"] * (V - p["VNa"]) + p["gKd"] * g["n_inf"] ** 4 * (V - p["VK"])
            + p["gA"] * a["A3_inf"] * a["B_inf"] * (V - p["VK"]) + p["gCa"] * _cs.mca_inf(V) ** 2 * (V - p["VCa"])
            + p["gleak"] * (V - p["Vleak"]))


def run(inputs, settings):
    return {"I": i_ss(inputs["V"], inputs) - i_ss(inputs["V_rest"], inputs)}
