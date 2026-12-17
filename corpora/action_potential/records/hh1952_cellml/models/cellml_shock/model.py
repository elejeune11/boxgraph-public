# The port of hodgkin_huxley_1952.cellml (cellml_membrane, loaded unchanged) run with the paper's
# protocol in place of the file's: no stimulus current; the file's initial state settles until the file's
# stimulus onset t_on, then V is displaced by dep0 at once (a short shock, hodgkin1952d p. 522). The
# protocol is ours; the equations and every value are the file's.
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("cellml_core", Path(__file__).parent.parent / "cellml_membrane" / "model.py")
core = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(core)

BN_SIGN = 1.0


def run(inputs, settings):
    return core.run_with(inputs, {**settings, "protocol": "shock"}, BN_SIGN)
