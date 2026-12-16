# The myocardial reconstruction uses "a truncated Gaussian filter ... truncated to a width of 1.5 standard
# deviations" (p. 6): read here as a Gaussian whose value at the k-space edge is h = 1.5 standard deviations
# from the centre. Sidelobe and FWHM are relative to the unwindowed readout.
import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location(
    "kellman2017_psf_g", Path(__file__).resolve().parent.parent / "hann_window_psf" / "_psf.py")
_psf = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_psf)


def run(inputs, settings):
    n = int(round(inputs["N"]))
    h = inputs["h"]
    step = 1.0 / settings["samples_per_pixel"]
    k = (np.arange(n) - (n - 1) / 2.0) / (n / 2.0)
    gauss = np.exp(-0.5 * (h * k) ** 2)
    rect = np.ones(n)
    sidelobe = _psf.first_sidelobe(gauss, step) / _psf.first_sidelobe(rect, step)
    broadening = float(_psf.fwhm(gauss, step) / _psf.fwhm(rect, step)) - 1.0
    return {"sidelobe": 100.0 * sidelobe, "broadening": 100.0 * broadening}
