"""Fig. 7, curve B (10% sodium sea water, derived from A by the independence principle), as drawn."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("fig7_lines", os.path.join(os.path.dirname(os.path.abspath(__file__)), "fig7_lines.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)

read = L.reader("B")
