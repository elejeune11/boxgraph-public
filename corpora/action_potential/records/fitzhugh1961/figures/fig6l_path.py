"""Fig. 6, left (PDF p. 13): the path of an HH action potential in the (n, h) plane, a narrow loop
whose outgoing and returning branches run within a few line widths of each other and cross; h
against n. It is read as one band: ink runs less than 60 px apart in a column are joined, so each
value's interval covers both branches (the value is the band's centre).

Calibration by _plane.calibrate: the h labels 1.0 and 0.5 on stubs left of the h axis, and h = 0
at the corner with the n axis; the n labels 0.5 and 1.0 on stubs below the n axis, and n = 0 at
the h axis (its label "0" sits under the corner). Seed: the top ink run between h = 0.45 and
h = 0.35 in the column of n = 0.5 (the loop; nothing else is there). Columns where the broken
projection lines or the line h + n = 0.85 meet the loop are not read."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_plane", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_plane.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)


def read(image, at):
    cal = P.calibrate(image, yvals=(1.0, 0.5, 0.0), xvals=(0.5, 1.0), x_at_axis=0.0)
    return P.read_curve(image, at, 0.5, 0, 0.45, 0.35, cal=cal, close=60)
