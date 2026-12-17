# ISI statistics under constant current (Fig. 2) for the current noise model: Eq. 1* (Goldwyn & Shea-Brown
# 2011, p. 2), C dV/dt = (HH terms) + I + xi_V(t), with xi_V(t) = sigma eta(t), eta Gaussian white noise
# with E[eta(t) eta(t')] = delta(t - t') (p. 6). In Euler-Maruyama the noise adds sigma sqrt(dt) Z / C to V
# in each step (sigma in uA/cm2 ms^0.5, dt in ms). The simulator and its numerics are those of
# syst_size_isi (built_from); the gating variables follow the deterministic Eq. 2.
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("isi", Path(__file__).parent.parent / "syst_size_isi" / "model.py")
isi = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(isi)


def run(inputs, settings):
    return isi.simulate("current", inputs, settings)
