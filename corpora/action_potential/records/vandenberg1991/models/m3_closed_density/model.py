# Model 3 closed-time density between openings, per histogram bin. Rates k = A exp(q V/(RT/F)) in
# 1/s; times in ms. Closed set: C1, C2, C3, I (I -> C2 by i); exit to O from C3 by c; start in C3.
import numpy as np
from scipy.linalg import expm


def run(inputs, settings):
    V, kT = inputs["V"], inputs["RT_F"]
    a, b, c, d, f, g = (inputs["A_" + r] * np.exp(inputs["q_" + r] * V / kT) for r in "abcdfg")
    i = inputs["i"]
    Q = np.array([
        [-a, a, 0.0, 0.0],
        [b, -(a + b + g), a, g],
        [0.0, b, -(b + c), 0.0],
        [0.0, i, 0.0, -i],
    ]) * 1e-3                                  # 1/ms
    qco = np.array([0.0, 0.0, c * 1e-3, 0.0])
    p0 = np.array([0.0, 0.0, 1.0, 0.0])
    p_end = p0 @ np.linalg.solve(-Q, qco)      # probability the interval ends in an opening
    dens = p0 @ expm(Q * inputs["t"]) @ qco / p_end
    return {"P": float(inputs["w"] * dens)}
