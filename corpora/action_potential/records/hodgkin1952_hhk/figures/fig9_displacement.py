"""Fig. 9 (p. 11): initial displacement after a short shock against the shock charge, axon 17,
6 degC. Scale bars labelled 120 mV. The uppermost leader (label 157) is skipped: the caption says
that curve's initial displacement cannot be seen. The leader labelled '11.8 to 12' is read at 11.8
(several curves start there). Shared reading in _fig8_9.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig8_9", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig8_9.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read(image, at, mv=120.0, skip_upper_top=1)
