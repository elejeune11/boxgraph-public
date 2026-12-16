# Port to Python of PulseAnalyse's FIR filter design (our code, not the author's):
#   archive/PulseAnalyse10.m lines 345-348 (elim_vhfs2), the same design in lines 273-276 (elim_vlfs),
#   307-310 (elim_vhfs) and PulseAnalyse.m lines 380-384 (create_lpf):
#   kaiserord([Fstop Fpass]/(fs/2), [1 0], [Dstop Dpass]) then fir1(N, Wn, TYPE, kaiser(N+1, BETA), 'scale').
# The code reads the -3 dB point off a freqz plot of the single-pass filter (commented lines 350-354);
# here it is found by root-finding on |H(f)|. The code then applies the filter forwards and backwards
# (filtfilt, line 358), whose response is |H|^2: its -3 dB point is returned as well.
import math

import numpy as np
from scipy.optimize import brentq
from scipy.signal import firwin, freqz


def _kaiserord(f_lo, f_hi, dev_band1, dev_band2):
    """MATLAB kaiserord for a two-band low-pass, mags [1 0]; edges normalised to Nyquist (fsamp = 2)."""
    dev = min(dev_band1 / 1.0, dev_band2)            # devs ./ mags, zero mags left as they are
    A = -20.0 * math.log10(dev)
    if A > 50:
        beta = 0.1102 * (A - 8.7)
    elif A > 21:
        beta = 0.5842 * (A - 21) ** 0.4 + 0.07886 * (A - 21)
    else:
        beta = 0.0
    dw = 2 * math.pi * (f_hi - f_lo) / 2.0             # edges / fsamp -> cycles per sample, in rad
    n = math.ceil((A - 7.95) / (2.285 * dw))
    wn = (f_lo + f_hi) / 2.0
    return n, wn, beta


def _gain(b, f_norm):
    _, h = freqz(b, 1, worN=[math.pi * f_norm])
    return abs(h[0])


def run(inputs, settings):
    fs = inputs["fs"]
    nyq = fs / 2.0
    # the code passes [Fstop Fpass] with mags [1 0]: Fstop is the edge of the band kept
    f_lo, f_hi = inputs["Fstop"] / nyq, inputs["Fpass"] / nyq
    n, wn, beta = _kaiserord(f_lo, f_hi, inputs["Dstop"], inputs["Dpass"])
    b = firwin(n + 1, wn, window=("kaiser", beta), scale=True)
    target = 10 ** (-3.0 / 20.0)
    f3 = brentq(lambda f: _gain(b, f) - target, 1e-6, f_hi, xtol=1e-12)
    target2 = math.sqrt(target)                        # |H|^2 = -3 dB  <=>  |H| = -1.5 dB
    f3ff = brentq(lambda f: _gain(b, f) - target2, 1e-6, f_hi, xtol=1e-12)
    return {"f3db": f3 * nyq, "f3db_norm": f3, "f3db_filtfilt": f3ff * nyq, "order": float(n)}
