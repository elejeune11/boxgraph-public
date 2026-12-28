# The Hodgkin-Huxley membrane as Clay (2005) restates it, Eqs. 2, 3 and 5 (pp. 62-64):
#   dV/dt = -(I_K + I_Na + I_L + I_stim)/C,  I_K = gK' n^4 (V - E_K),  I_Na = gNa' m^3 h (V - E_Na),  I_L = gL (V - E_L)
# with HH's constants of b_n. The rates, the integrator, the resting state, the
# sign of the stimulus and the outputs are those of revised_membrane (see its header).
import importlib.util
from pathlib import Path

_s = importlib.util.spec_from_file_location("clay2005_revised", Path(__file__).parent.parent / "revised_membrane" / "model.py")
M = importlib.util.module_from_spec(_s)
_s.loader.exec_module(M)


def membrane(inputs):
    return M.Membrane(inputs, M.KNx(inputs), M.NaHH(inputs), "ohmic", False)


def run(inputs, settings):
    return M.pulse(membrane(inputs), inputs, settings, False)
