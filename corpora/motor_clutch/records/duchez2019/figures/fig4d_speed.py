"""Fig. 4D left (PDF p. 7): U87 speed on the soft, medium and stiff regions, box medians. See _boxes.py."""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("duchez_boxes", Path(__file__).with_name("_boxes.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    # the fifth run found at the bottom is the corner with the x axis, not a labelled tick
    return m.read_boxes(image, ["0.8", "0.6", "0.4", "0.2", None], 3)
