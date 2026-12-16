"""Fig. 4 A during the pulse: ionic current in sea water, pulse of about 1.1 msec"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig4", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig4.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read(image, at, 0, "R", (2809, 1435), (3322, 906), "A during the pulse")
