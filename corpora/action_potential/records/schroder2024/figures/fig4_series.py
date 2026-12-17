"""Fig. 4a / 4b and Fig. S4a / S4b: one series of markers with SD error bars against the number of training
samples (log x axis). The y tick labels and the series colour are chosen from the crop itself: the reader
tries each known label set and keeps the one whose tick count matches; the colour is given per reading
by the file that imports this one. x is calibrated on the labelled decades 10^4, 10^5 (and 10^6 where
drawn), checked against the minor ticks."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sbmi_lib as L  # noqa: E402

# y tick labels as printed, bottom to top, per panel
Y_LABELS = {
    "fig4a": [0.0, 0.5, 1.0, 1.5, 2.0],
    "fig4b": [7.0, 8.0, 9.0, 10.0, 11.0],
    "figS4a": [10.0, 15.0, 20.0, 25.0],
    "figS4b": [15.0, 20.0, 25.0, 30.0],
}
X_DECADES = {"fig4a": [1e4, 1e5], "fig4b": [1e4, 1e5], "figS4a": [1e4, 1e5, 1e6], "figS4b": [1e4, 1e5, 1e6]}


SERIES = [(31, 119, 180), (255, 127, 14), (148, 103, 189), (23, 190, 207), (214, 39, 40)]  # tab10 inks


def read_line(image, at, panel, rgb, tol=50):
    """A horizontal reference line (the red 'gt-samples' or the dashed grey 'prior') at the x positions `at`."""
    ycal, _ = L.y_cal(image, Y_LABELS[panel])
    xcal, _ = L.log_x_cal(image, X_DECADES[panel])
    return L.read_hline(image, ycal, xcal, rgb, at, tol=tol, what="reference line")


def read_panel(image, at, panel, rgb, tol=40):
    ycal, _ = L.y_cal(image, Y_LABELS[panel])
    xcal, _ = L.log_x_cal(image, X_DECADES[panel])
    own = [tuple(c) for c in (rgb if isinstance(rgb, list) else [rgb])]
    others = [s for s in SERIES if s not in own]
    return L.read_errorbar_series(image, ycal, xcal, rgb, at, tol=tol, marker_min_r=5, other_ink=others,
                                  what="marker")
