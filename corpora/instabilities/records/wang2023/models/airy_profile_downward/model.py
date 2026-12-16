import importlib.util
from pathlib import Path


def run(inputs, settings):
    path = Path(__file__).resolve().parent.parent / "airy_profile" / "model.py"
    spec = importlib.util.spec_from_file_location("wang2023_airy_profile", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.profile(inputs, -1.0)
