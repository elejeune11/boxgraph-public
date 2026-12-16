# Single-shot readout: the paper states the 70 ms SSFP readout follows from 3-fold acceleration and partial
# Fourier 3/4 (p. 5), and that the AIF k-space centre was at pulse N = 9 with parallel imaging factor 2.
# One RF pulse per acquired phase-encode line; linear order, the centre line counted from the first line.
import math


def run(inputs, settings):
    Ny, R, pf, TR = inputs["Ny"], inputs["R"], inputs["pf"], inputs["TR"]
    n = math.ceil(Ny * pf / R - 1e-9)
    centre = math.floor(Ny / (2 * R) + 1e-9) + 1
    return {"n": float(n), "N_centre": float(centre), "T_img": n * TR}
