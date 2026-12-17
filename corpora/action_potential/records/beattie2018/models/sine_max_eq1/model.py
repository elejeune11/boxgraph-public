"""Eq. 1 evaluated over the sinusoidal section of Pr7: the highest potential the clamp reaches."""
import numpy as np


def run(inputs, settings):
    dt = settings.get("dt_ms", 0.01)
    t = np.arange(inputs["t_start"], inputs["t_end"] + 0.5 * dt, dt)
    tt = t - inputs["t0"]
    v = (inputs["V0"] + inputs["A1"] * np.sin(inputs["w1"] * tt) + inputs["A2"] * np.sin(inputs["w2"] * tt)
         + inputs["A3"] * np.sin(inputs["w3"] * tt))
    return {"V_max": float(v.max())}
