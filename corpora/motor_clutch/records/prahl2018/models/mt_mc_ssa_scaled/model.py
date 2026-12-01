# Variant of mt_mc_ssa: Eq. 7 with URN2 scaled by the summed rate. The engine is mc_ssa's.
import importlib.util
import os

_HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("prahl2018_mc_ssa", os.path.join(_HERE, "..", "mc_ssa", "model.py"))
_eng = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_eng)


def run(inputs, settings):
    r = _eng.simulate(inputs, settings, select="scaled", microtubule=True)
    return {"F_trac": r["F_trac"], "v_flow": r["v_flow"]}
