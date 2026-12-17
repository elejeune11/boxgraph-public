# The corrected variant of code_isi: the same adapter, with the settings' `fixes` (three lines of the Fox and Lu
# model, listed in code_isi/model.py FIXES) replaced in the released text before it is executed.
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("code_isi_adapter", Path(__file__).resolve().parent.parent / "code_isi" / "model.py")
_isi = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_isi)


def run(inputs, settings):
    return _isi.run(inputs, settings)
