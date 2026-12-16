# Variant of traction_relation_eq2_17: the relation (2.17) solved for the traction as printed, with
# K of case 1 taken with the opposite sign (model substrate_K_signfix), K = -pi (D222 - D12 D22)/D22^2.
import importlib.util
from pathlib import Path


def _load(name, label):
    p = Path(__file__).resolve().parent.parent / name / "model.py"
    spec = importlib.util.spec_from_file_location(label, p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(inputs, settings):
    K = _load("substrate_K_signfix", "hutchinson2013_K_signfix").run({"r": inputs["r"]}, settings)["K_case1"]
    rel = _load("traction_relation_eq2_17", "hutchinson2013_traction_relation")
    return {"T": rel.traction(K, float(inputs["U"]))}
