"""Fig. 10 (p. 19): h_oo against V, open markers of axons 38, 39 (displaced -1.5 mV) and 39*
(displaced -12 mV), and the curve of eqn. (25). x ticks -100 ... +50 mV point up from the x axis;
y ticks 0.1 ... 1.0 point right from the left axis (the right axis repeats them and is cut off by
the plot box). The legend is excluded."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_g", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_g.py"))
G = importlib.util.module_from_spec(_s)
_s.loader.exec_module(G)

SPEC = dict(
    XL=[-100, -90, -80, -70, -60, -50, -40, -30, -20, -10, 0, 10, 20, 30, 40, 50],
    YL=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0],
    # ticks at least 25 px: the curve runs 12-21 px above the x axis for V < -40 mV
    cal=dict(x_side="above", y_side="right", tick=(25, 90), xspan=(200, 3220)),
    exclude=[(1030, 280, 1400, 740)],
    box=(170, 0, 3220, 1986),
    markers=dict(radius=9, min_area=600, open_max=0.9),
)
CSPEC = dict(SPEC, box=(170, 0, 3220, 2120))
