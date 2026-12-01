"""Fig. S4 (PDF p. 19): speed on the soft, medium and stiff regions for T98G, MDA-MB-231, HT1080 and
BJ-5ta cells, notched box plots; the medians, read by `read_boxes` in _kit.py (see _boxes.py).
The tick labels of each panel, top to bottom, matched to the ticks found (unlabelled minor ticks
between labelled ones are given their values; a label at the axis corner off the tick spacing is
left out as None)."""
import importlib.util
from pathlib import Path

PANELS = {"t98g": ["0.8", "0.6", "0.5", "0.4", "0.2", "0"],  # one minor tick at 0.5
          "mda231": ["0.5", "0.4", "0.3", "0.2", "0.1", None],  # labelled 0.4 and 0.2; minor ticks at 0.1 steps
          "ht1080": ["0.6", "0.5", "0.4", "0.3", "0.2", "0.1", "0"],  # labelled 0.6, 0.4, 0.2
          "bj5ta": ["0.8", "0.6", "0.4", "0.2", None]}


def read_panel(image, name):
    spec = importlib.util.spec_from_file_location("duchez_boxes", Path(__file__).with_name("_boxes.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.read_boxes(image, PANELS[name], 3)
