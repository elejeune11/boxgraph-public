# The AIF reconstruction uses "a true Hanning window" (p. 6); the paper gives the PSF beyond 10 pixels with
# and without the window and the loss of resolution at FWHM. The window spans the N acquired readout samples.
import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("kellman2017_psf", Path(__file__).with_name("_psf.py"))
_psf = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_psf)


def run(inputs, settings):
    n = int(round(inputs["N"]))
    d = inputs["d"]
    step = 1.0 / settings["samples_per_pixel"]
    hann = np.sin(np.pi * (np.arange(n) + 0.5) / n) ** 2
    rect = np.ones(n)
    x = np.arange(d, n / 2.0 + step, step)
    level_hann = float(_psf.psf(hann, x).max())
    level_rect = float(_psf.psf(rect, x).max())
    broadening = float(_psf.fwhm(hann, step) / _psf.fwhm(rect, step)) - 1.0
    return {"level_hann": 100.0 * level_hann, "level_rect": 100.0 * level_rect, "broadening": 100.0 * broadening}
