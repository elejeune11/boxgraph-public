# The leak offset EL_off = E_L - E_R at which the file's total ionic current is zero at V = E_R, with
# m, h, n at the steady state of the file's own rates there (rates loaded from cellml_rates, as written):
#   i_Na = g_Na m^m_pow h (V - E_Na), E_Na = E_R + ENa_off     (hodgkin_huxley_1952.cellml lines 142-169)
#   i_K  = g_K n^n_pow (V - E_K),     E_K  = E_R - EK_off      (lines 364-390)
#   i_L  = g_L (V - E_L),             E_L  = E_R + EL_off      (lines 495-516)
#   0 = i_Na + i_K + i_L at V = E_R   =>   EL_off = (i_Na + i_K)/g_L
# The condition is hodgkin1952d's (Table 3 footnote, p. 520); the file states only the number. The sign
# of the beta_n exponent does not enter: at V = E_R the file's (V + 75) is zero, so beta_n is the same
# either way.
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("cellml_rates_core", Path(__file__).parent.parent / "cellml_rates" / "model.py")
R_ = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R_)


def run(inputs, settings):
    p = inputs
    V = p["E_R"]
    am, bm, ah, bh, an, bn = R_.rates(p, V)
    m0, h0, n0 = am / (am + bm), ah / (ah + bh), an / (an + bn)
    iNa = p["g_Na"] * m0 ** p["m_pow"] * h0 * (V - (p["E_R"] + p["ENa_off"]))
    iK = p["g_K"] * n0 ** p["n_pow"] * (V - (p["E_R"] - p["EK_off"]))
    return {"EL_off": (iNa + iK) / p["g_L"]}
