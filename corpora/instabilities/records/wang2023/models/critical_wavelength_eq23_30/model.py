import importlib.util
import math
from pathlib import Path


def _eq32():
    path = Path(__file__).resolve().parent.parent / "critical_time_eq32" / "model.py"
    spec = importlib.util.spec_from_file_location("wang2023_critical_time_eq32", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def run(inputs, settings):
    tc = _eq32().run(inputs, settings)["tc"]
    h, nu, V = inputs["h"], inputs["nu"], inputs["V"]
    B = h ** 3 / (12.0 * (1.0 - nu ** 2))
    pc = h * V * tc
    return {"lam_c": 2.0 * math.pi * math.sqrt(2.0 * B / pc), "pc": pc}
