"""Fig. 2: the top of the tail of inward current after each pulse, records C-G (A and B show
no separate tail)."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig2", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig2.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)

RECORDS = [
    ("C", (187, 1411), (573, 906)),
    ("D", (187, 2476), (702, 1516)),
    ("E", (187, 3711), (1204, 2655)),
    ("F", (187, 4613), (1868, 3957)),
    ("G", (187, 5498), (2682, 5110)),
]


def read(image, at):
    return F.read_tops(image, RECORDS)
