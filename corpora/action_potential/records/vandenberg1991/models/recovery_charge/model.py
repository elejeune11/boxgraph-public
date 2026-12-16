# Voltage dependence, in elementary charges, of the overall rate of recovery from inactivation:
# the rate 1/tau taken as exp(-q V/(RT/F)), so q = (RT/F) d ln(tau)/dV, by least squares over the curve.
import numpy as np


def run(inputs, settings):
    V = np.asarray(inputs["tau"]["x"], dtype=float)
    tau = np.asarray(inputs["tau"]["y"], dtype=float)
    ok = np.isfinite(V) & np.isfinite(tau) & (tau > 0)
    slope = np.polyfit(V[ok], np.log(tau[ok]), 1)[0]
    return {"q": float(slope * inputs["RT_F"])}
