# The bar_stats_pd logic applied to the platelet aggregation counts of Fig. 11d.
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "polacheck_bar_stats_pd", Path(__file__).resolve().parent.parent / "bar_stats_pd" / "model.py")
_bs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_bs)


def run(inputs, settings):
    c = inputs["C"]
    return _bs.group_stats(c["x"], c["y"], inputs["n"])
