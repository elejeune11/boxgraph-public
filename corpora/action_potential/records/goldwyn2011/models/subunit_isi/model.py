# ISI statistics under constant current (Fig. 2) for the subunit noise model: Eq. 1 with m, h, n obeying
# Eq. 2* with the noise covariance of Eq. 3 (Goldwyn & Shea-Brown 2011, pp. 2-3), N = N_Na for m and h and
# N_K for n; a noisy x is put back in [0, 1] when it leaves it (the paper does not say). The simulator and
# its numerics are those of syst_size_isi (built_from).
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("isi", Path(__file__).parent.parent / "syst_size_isi" / "model.py")
isi = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(isi)


def run(inputs, settings):
    return isi.simulate("subunit", inputs, settings)
