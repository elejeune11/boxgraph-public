"""Fig. S1B (PDF p. 38): histogram of Rab14-normalized CD44 expression of deceased TCGA patients
(translucent pink bars, drawn over the living patients' light blue bars; mauve where both cover).
x = the bin's printed label (0.25 ... 3, under the bin's middle); the ticks lie half a bin either
side. The legend is left out. A raster (JPEG) figure. Method and intervals: _kit2.py
(read_overlaid_hist)."""
import importlib.util
from pathlib import Path

CONFIG = {"ylabels": [0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3], "yband": [0, 0.2],
          "ticks": [0.125, 0.375, 0.625, 0.875, 1.125, 1.375, 1.625, 1.875, 2.125, 2.375, 2.625, 2.875, 3.125],
          "own": [232, 136, 136], "other": [152, 184, 216], "both": [168, 100, 118],
          "exclude": [[0.72, 0.3, 1.0, 0.5]]}


def read(image, at):
    spec = importlib.util.spec_from_file_location("klank2017_kit2", Path(__file__).with_name("_kit2.py"))
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_overlaid_hist(image, at, CONFIG)
