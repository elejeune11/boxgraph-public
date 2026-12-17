"""Beattie et al. 2018, Eqs. 3-7: the four-state hERG model (Fig. 4B) under the steady-activation
protocol Pr3, giving the normalised peak tail-current I-V curve of Fig. 5D (left).

The state equations (3)-(6) are linear in [C], [O], [I], [IC] at a fixed voltage, so each
constant-voltage segment of a square-step protocol is solved exactly with a matrix exponential
(no time-stepping error). Units: ms, mV, rates in 1/ms, P_even in 1/mV.

The solver functions here are also used by the Pr4 and Pr5 models of this record.
"""
import numpy as np
from scipy.linalg import expm


def rates(p, v):
    """k1..k4 of Fig. 4B at voltage v (mV): k1 = P1 exp(P2 V), k2 = P3 exp(-P4 V),
    k3 = P5 exp(P6 V), k4 = P7 exp(-P8 V)."""
    k1 = p["P1"] * np.exp(p["P2"] * v)
    k2 = p["P3"] * np.exp(-p["P4"] * v)
    k3 = p["P5"] * np.exp(p["P6"] * v)
    k4 = p["P7"] * np.exp(-p["P8"] * v)
    return k1, k2, k3, k4


def generator(p, v):
    """Matrix Q with d[x]/dt = Q x for x = ([C], [O], [I], [IC]), as Eqs. 3-5 with [IC] from Eq. 6
    (written for all four states; the columns sum to zero, so Eq. 6 is conserved)."""
    k1, k2, k3, k4 = rates(p, v)
    return np.array([
        [-(k1 + k3), k2, 0.0, k4],          # Eq. 3: d[C]/dt
        [k1, -(k2 + k3), k4, 0.0],          # Eq. 4: d[O]/dt
        [0.0, k3, -(k2 + k4), k1],          # Eq. 5: d[I]/dt
        [k3, 0.0, k2, -(k1 + k4)],          # d[IC]/dt, implied by Eq. 6
    ])


def steady_state(p, v):
    q = generator(p, v)
    a = np.vstack([q[:3], np.ones(4)])
    b = np.array([0.0, 0.0, 0.0, 1.0])
    return np.linalg.solve(a, b)


def advance(p, x, v, duration):
    return expm(generator(p, v) * duration) @ x


def sample(p, x, v, duration, dt):
    """States sampled every dt over a constant-voltage segment (t = 0, dt, ..., duration)."""
    n = int(round(duration / dt))
    step = expm(generator(p, v) * dt)
    out = np.empty((n + 1, 4))
    out[0] = x
    for i in range(n):
        out[i + 1] = step @ out[i]
    return out


def run_steps(p, x, segments):
    """Advance through [(v, duration), ...]."""
    for v, d in segments:
        x = advance(p, x, v, d)
    return x


def params(inputs):
    return {k: inputs[k] for k in ("P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8")}


def run(inputs, settings):
    p = params(inputs)
    v_hold = inputs["V_hold"]
    v_leak = inputs["V_leak"]
    t_leak = inputs["t_leak"]
    v_tail = inputs["V_tail"]
    t_step = inputs["t_step"]
    ek = inputs["E_K"]
    v_first, v_last, dv = inputs["V_first"], inputs["V_last"], inputs["V_increment"]
    pre_hold = settings.get("pre_hold_ms", 250.0)      # -80 mV before the leak step (Pr7 timing, p. 22)
    post_hold = settings.get("post_hold_ms", 200.0)    # -80 mV after the leak step
    dt = settings.get("dt_ms", 0.1)                    # 10 kHz sampling (p. 20)
    # the printed peak window is in recording time; protocol time = recording time - offset
    w0 = inputs["window_start"] - inputs["t_offset"]
    w1 = inputs["window_end"] - inputs["t_offset"]
    t_tail_start = pre_hold + t_leak + post_hold + t_step
    vsteps = np.arange(v_first, v_last + 0.5 * dv, dv)
    x0 = steady_state(p, v_hold)
    peaks = []
    for vs in vsteps:
        x = run_steps(p, x0, [(v_hold, pre_hold), (v_leak, t_leak), (v_hold, post_hold), (vs, t_step)])
        # inside the tail step: from its start to the window's end, sampled
        if w0 < t_tail_start - 1e-9:
            raise ValueError("peak window starts before the tail step")
        x = advance(p, x, v_tail, w0 - t_tail_start)
        tr = sample(p, x, v_tail, w1 - w0, dt)
        current = tr[:, 1] * (v_tail - ek)   # Eq. 7 with G_Kr = 1 (normalised away below)
        peaks.append(float(np.max(current)))
    peaks = np.array(peaks)
    return {"I_norm": {"x": [float(v) for v in vsteps], "y": [float(y) for y in peaks / peaks.max()]}}
