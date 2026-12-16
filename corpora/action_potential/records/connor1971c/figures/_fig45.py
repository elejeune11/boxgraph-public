"""Figs. 4 and 5 (p. 12): the time constants and steady-state values of g_K, straight-line
interpolations used in the computations.

Calibration (both figures): the y axis is at 0 mV; x ticks below the axis every 10 mV from -50 to
+30 mV (labels printed at -40, -20, 0, +20; -50 is the unlabelled tick at the axis's left end, the
others evenly between). Fig. 4: y ticks crossing the axis every 50 msec from 50 to 300 (labels
printed at 100, 200, 300). Fig. 5: y ticks every 0.5 umho from 0.5 to 2.0 (labels printed at 0.5,
1 and 2.0; 1.5 evenly between). See _cs.py for the method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_cs", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cs.py"))
_cs = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_cs)

XL = [-50, -40, -30, -20, -10, 0, 10, 20, 30]


def read4(image, at, seeds):
    cal = _cs.calibrate(image, XL, [50, 100, 150, 200, 250, 300])
    return _cs.read_traced(cal, _cs.line_mask(cal), at, seed=seeds)


def read5(image, at, seeds):
    cal = _cs.calibrate(image, XL, [0.5, 1.0, 1.5, 2.0])
    return _cs.read_traced(cal, _cs.line_mask(cal), at, seed=seeds)
