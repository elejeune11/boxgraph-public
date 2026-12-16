"""Fig. 8 (p. 17): m_oo against V, open markers of axons 17, 20, 21 and the curve of eqn. (22).
x ticks every 5 mV (labels -110 ... +10 every 10 mV; the unlabelled ticks between are as long and
are matched as the fives) point up from the x axis; y ticks every 0.05 (labels 0 ... 1.0 every
0.1, same rule) point right from the left axis, 0 on the x axis line. The legend (top right) is
excluded."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_g", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_g.py"))
G = importlib.util.module_from_spec(_s)
_s.loader.exec_module(G)

SPEC = dict(
    XL=[-115 + 5 * k for k in range(26)],
    # the ticks 0.05 ... 1.05 (the top one unlabelled, at the end of the axis); the x axis line
    # (labelled 0) lies ~9 px below where the regular tick spacing puts 0, so it is not used
    YL=[k / 20 for k in range(1, 22)],
    cal=dict(x_side="above", y_side="right", tick=(20, 90)),
    exclude=[(1830, 0, 2250, 340)],
    box=(170, 0, 2773, 1985),
    markers=dict(radius=9, min_area=600, open_max=0.9),
)
CSPEC = dict(SPEC, box=None)
