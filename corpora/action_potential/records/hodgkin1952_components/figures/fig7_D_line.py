"""Fig. 7, line D (the leak line through the origin from which sodium currents are measured), as drawn."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("fig7_lines", os.path.join(os.path.dirname(os.path.abspath(__file__)), "fig7_lines.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)

read = L.reader("D")
