# Where the sustained current of the Vandenberg-Bezanilla model is largest (p. 75: "a peak amplitude ... at -15 mV"):
# the potential, on a grid of settings.step mV, at which the inward steady-state current of vb_persistent_corrected peaks.
# None if the largest value lies at an end of the grid.
import importlib.util
from pathlib import Path

_s = importlib.util.spec_from_file_location("clay2005_vbp", Path(__file__).parent.parent / "vb_persistent" / "model.py")
P = importlib.util.module_from_spec(_s)
_s.loader.exec_module(P)


def run(inputs, settings):
    n = int(round((settings["hi"] - settings["lo"]) / settings["step"]))
    vs = [settings["lo"] + settings["step"] * i for i in range(n + 1)]
    amps = [P.sustained({**inputs, "V": v}, False)["amplitude"] for v in vs]
    i = max(range(len(vs)), key=lambda j: amps[j])
    return {"V_peak": vs[i] if 0 < i < n else None}
