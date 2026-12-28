# ghk_tail_from_step applied to each pulse duration in turn. The durations read off the figure differ from the
# printed ones by a fraction of a ms, so currents and K_o are paired in order of duration.
import importlib.util
import os

_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ghk_tail_from_step", "model.py")
_s = importlib.util.spec_from_file_location("ghk_tail_from_step_model", _p)
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)


def run(inputs, settings):
    cur = sorted(zip(inputs["I_step"]["x"], inputs["I_step"]["y"]))
    ko = [k for _, k in sorted(zip(inputs["Ko"]["x"], inputs["Ko"]["y"]))]
    if len(cur) != len(ko):
        raise ValueError("one K_o is needed for each pulse duration")
    fixed = {k: inputs[k] for k in ("V_step", "V_tail", "Ki", "kTq")}
    return {"I_tail": {"x": [t for t, _ in cur],
                       "y": [_m.run({**fixed, "I_step": i, "Ko": k}, {})["I_tail"] for (_, i), k in zip(cur, ko)]}}
