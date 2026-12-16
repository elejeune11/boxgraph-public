"""Fig. 5 (p. 12): n_oo against V, open markers of axons 15-21 and the curve of eqn. (9).
x ticks -110 ... +60 mV point up from the x axis; y ticks 0.1 ... 1.0 point right from the left
axis, 0 on the x axis line. The legend block (Axon 15-21) is excluded."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_g", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_g.py"))
G = importlib.util.module_from_spec(_s)
_s.loader.exec_module(G)

SPEC = dict(
    XL=[-110, -100, -90, -80, -70, -60, -50, -40, -30, -20, -10, 0, 10, 20, 30, 40, 50, 60],
    YL=[0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0],
    cal=dict(x_side="above", y_side="right", tick=(20, 90), y_zero_on_axis=True),
    exclude=[(2300, 0, 3000, 780)],
    markers=dict(radius=9, min_area=600, open_max=0.9),
    deskew=True,   # the scan is tilted: the x axis falls ~25 px over its length at 800 dpi
)
