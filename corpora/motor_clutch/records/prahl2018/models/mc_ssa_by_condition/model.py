# mc_ssa at one bar of Fig. 4C: nmotor and nclutch looked up from the legend's per-bar tables.
import importlib.util
import os

_HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("prahl2018_mc_ssa", os.path.join(_HERE, "..", "mc_ssa", "model.py"))
_eng = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_eng)

SELECT = "printed"


def params(inputs):
    i = int(round(inputs["bar"]))
    nm = {int(round(x)): y for x, y in zip(inputs["nm_by"]["x"], inputs["nm_by"]["y"])}[i]
    nc = {int(round(x)): y for x, y in zip(inputs["nc_by"]["x"], inputs["nc_by"]["y"])}[i]
    p = {k: inputs[k] for k in ("Fm", "vm", "kon", "koff", "Fb", "kc", "ksub")}
    p.update(nm=nm, nc=nc)
    return p


def run(inputs, settings, select=SELECT):
    r = _eng.simulate(params(inputs), settings, select=select)
    return {"F_trac": r["F_trac"], "v_flow": r["v_flow"]}
