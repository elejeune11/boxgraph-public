"""MSD of the 1D Monte Carlo motor-clutch cell (Fig. 5h), at one delay time.

Runs the simulation of ../mc1d_migration (same inputs and settings) and returns
the time-averaged mean squared displacement of the cell position D (Eq. 13)
at delay `lag`, averaged over every window and every simulated cell.  The
position is recorded every `record_dt` s.  The paper does not say how its MSD
was averaged (reader's choice: time and ensemble average).
"""
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "mc1d_migration_model", os.path.join(_here, "..", "mc1d_migration", "model.py"))
_mc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mc)


def run(inputs, settings):
    traj = _mc.simulate(inputs, settings)[4]
    lag_s = float(inputs["lag"]) * 60.0
    steps = int(round(lag_s / float(settings["record_dt"])))
    return {"msd": _mc.msd(traj, steps) / 1.0e6}       # nm^2 -> um^2
