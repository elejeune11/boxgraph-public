# Cell class (FS or RS) of the released cell (our code), by pospischil2008's first criterion (p. 2): "the presence
# or absence of spike-frequency adaptation" in the response to a current pulse. The cell is cell_port's (the
# ported NEURON cell under the demo's pulse); spikes during the pulse by the shared spikes.spike_times;
# adaptation by the shared spikes.adaptation_index. Rule (settings; the thresholds of pospischil2008's own
# cell_class, q_class_rule): index <= a_fs -> "FS"; index >= a_rs -> "RS"; in between, or fewer than three
# spikes -> None. The rule cannot give IB or LTS, so it is compared only for the RS and FS cells.
import importlib.util
from pathlib import Path

from spikes import adaptation_index


def _load(name):
    spec = importlib.util.spec_from_file_location(f"pospischil_code_{name}", Path(__file__).parent.parent / name / "model.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_cell = _load("cell_port")


def run(inputs, settings):
    p = {k: float(inputs[k]) for k in _cell.PARAMS}
    _, _, times = _cell.pulse_spikes(p, settings)
    a = adaptation_index(times)
    if a is None:
        return {"cls": None}
    if a <= float(settings["a_fs"]):
        return {"cls": "FS"}
    if a >= float(settings["a_rs"]):
        return {"cls": "RS"}
    return {"cls": None}
