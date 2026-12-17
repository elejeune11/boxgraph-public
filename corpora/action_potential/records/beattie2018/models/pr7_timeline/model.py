"""Pr7 as listed in Appendix B1.4: the times of its voltage step changes, its total length, and the
length of the steps added before the sine section (which t0 compensates)."""
import numpy as np

ORDER = ["d_hold1", "d_leak", "d_hold2", "d_act", "d_close1", "d_hold3", "d_sine", "d_close2", "d_hold4"]


def run(inputs, settings):
    d = np.array([inputs[k] for k in ORDER])
    ends = np.cumsum(d)
    changes = ends[:-1]
    return {
        "total": float(ends[-1]),
        "step_times": {"x": [float(i + 1) for i in range(len(changes))], "y": [float(v) for v in changes]},
        "added_steps": float(inputs["d_act"] + inputs["d_close1"] + inputs["d_hold3"]),
    }
