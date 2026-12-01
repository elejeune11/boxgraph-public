# The ported simulation (../rod_sim_port, kinetic_simulation_si.m) driven by the ramp-and-hold
# extension protocol of the paper's Fig. 6b instead of testdata.txt: X0 -> X1 linearly over t_ramp,
# then held at X1 for t_hold. The code builds such protocols as sampled piecewise-linear trajectories
# (commented-out lines 24-25) and splines them like a measured one (lines 33-36); here the protocol
# is sampled every sample_dt seconds (an added choice) and passed to the same simulation.
# Outputs add the mean force, its s.d. and the mean number of unfolded units over the hold.
import importlib.util
import os

import numpy as np

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("_yao_code_rod_sim_port", os.path.join(_here, "..", "rod_sim_port", "model.py"))
_sim = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_sim)


def run(inputs, settings):
    X0, X1, t_ramp, t_hold = inputs["X0"], inputs["X1"], inputs["t_ramp"], inputs["t_hold"]
    dt = float(settings.get("sample_dt", 1.0))
    n = int(round((t_ramp + t_hold) / dt))
    time = [i * dt for i in range(n + 1)]
    ext = [X0 + (X1 - X0) * t / t_ramp if t < t_ramp else X1 for t in time]
    rows = _sim.simulate(time, ext, _sim.params(inputs), settings)
    out = _sim.stats(rows, inputs["vbs"]["y"])
    hold = [r for r in rows if r[0] >= t_ramp]
    fs = np.array([r[1] for r in hold])
    out.update(F_mean_hold=float(fs.mean()), F_sd_hold=float(fs.std(ddof=1)),
               N_unfolded_hold=float(np.mean([sum(r[2]) for r in hold])))
    return out
