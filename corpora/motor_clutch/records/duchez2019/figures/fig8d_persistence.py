"""Fig. 8D (PDF p. 10): U87 persistence, control and CK-666, box medians. See _boxes.py."""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("duchez_boxes", Path(__file__).with_name("_boxes.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.read_boxes(image, ["0.6", "0.4", "0.2", None], 2)  # the 0 label sits at the axis corner, off the tick spacing
