# Cell class (FS or RS) of the Na/Kd/M cell of cell_pulse, by the paper's first criterion (p. 2): "the
# presence or absence of spike-frequency adaptation" in the response to a depolarizing current pulse.
# The cell is integrated from rest under a step of I for t_pulse ms (cell_pulse.trace); spikes by the
# shared spikes.spike_times (defaults: 0 mV, hysteresis 10 mV); adaptation by the shared
# spikes.adaptation_index (the Allen index, 0 for regular firing, positive when firing slows).
# Rule (settings; the paper gives no number, q_class_rule): index <= a_fs -> "FS" (little or no
# adaptation); index >= a_rs -> "RS" (adaptation); in between, or fewer than three spikes -> None.
# This cell has no Ca2+ current, so it cannot burst: the IB and LTS labels are never given.
import importlib.util
from pathlib import Path

from spikes import adaptation_index, spike_times


def _load(name):
    spec = importlib.util.spec_from_file_location(f"pospischil2008_{name}", Path(__file__).parent.parent / name / "model.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_cell = _load("cell_pulse")


def run(inputs, settings):
    p = {k: float(inputs[k]) for k in _cell.PARAMS}
    ts, vs = _cell.trace(p, float(inputs["I"]), settings)
    times = spike_times(ts, vs)
    a = adaptation_index(times)
    if a is None:
        return {"cls": None}
    if a <= float(settings["a_fs"]):
        return {"cls": "FS"}
    if a >= float(settings["a_rs"]):
        return {"cls": "RS"}
    return {"cls": None}
