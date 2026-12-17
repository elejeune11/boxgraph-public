# The corrected variant of code_fixed_v: the same adapter, with the settings' `fixes` (three lines of the Fox and
# Lu model, listed in code_isi/model.py FIXES) replaced in the released text before it is executed.
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("code_fixed_v_adapter", Path(__file__).resolve().parent.parent / "code_fixed_v" / "model.py")
_fv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_fv)


def run(inputs, settings):
    return _fv.run(inputs, settings)
