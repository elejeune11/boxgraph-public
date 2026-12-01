# Variant of mc_ssa_by_condition: Eq. 7 with URN2 scaled by the summed rate.
import importlib.util
import os

_HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("prahl2018_mc_ssa_by_condition",
                                               os.path.join(_HERE, "..", "mc_ssa_by_condition", "model.py"))
_wrap = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_wrap)


def run(inputs, settings):
    return _wrap.run(inputs, settings, select="scaled")
