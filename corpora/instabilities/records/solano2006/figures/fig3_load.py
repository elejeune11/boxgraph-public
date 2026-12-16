"""Fig. 3 (p. 4): the rising 'Critical load' curve, right axis p_c."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("fig3_common", Path(__file__).with_name("fig3_common.py"))
_c = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_c)


def read(image, at):
    return _c.read_curve(image, at, "load")
