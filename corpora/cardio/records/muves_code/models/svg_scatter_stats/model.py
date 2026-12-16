# Agreement statistics of a released scatter plot (high_quality_images/*.svg, the paper's Figs. 1d and 4c as
# MATLAB exported them), computed from the markers' exact positions. Our own code (see _svg.py for the reading).
#
# Ports Immagini_per_Paper.m, which titles each plot "RMSE = " with mean(sqrt((y - x).^2)) (lines 353, 373, 411,
# 432): that expression is the mean absolute difference, so `mae` is the title's number as the script computes
# it. `rms` is the root mean square difference, what the name RMSE means. The Bland-Altman statistics (bias, SD
# with n - 1, limits bias -/+ k SD) are not in the released code; they are computed here with the difference
# taken in the order the setting `difference` names: "y - x" or "x - y" of the plot's axes.
# Settings: file (the SVG), xlim and ylim (the axis limits the script sets for that plot), to_um (micrometres
# per plotted unit: 1000 when the script divides lengths by 1000 to plot mm), difference.
import importlib.util
import math
import os

_HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("muves_code_svg", os.path.join(_HERE, "_svg.py"))
SVG = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(SVG)


def run(inputs, settings):
    s = SVG.text(settings["file"])
    groups = SVG.series(s, "circle")
    if len(groups) != 1:
        raise ValueError(f"expected one series of circle markers, found {len(groups)}")
    pts = SVG.to_data(groups[0][1], SVG.plot_box(s), settings["xlim"], settings["ylim"])
    f = float(settings["to_um"])
    if settings["difference"] == "y - x":
        d = [(y - x) * f for x, y in pts]
    elif settings["difference"] == "x - y":
        d = [(x - y) * f for x, y in pts]
    else:
        raise ValueError("difference must be 'y - x' or 'x - y'")
    n = len(d)
    # Immagini_per_Paper.m: mean(sqrt((a - b).^2)), the same for either order
    mae = sum(math.sqrt(v * v) for v in d) / n
    bias = sum(d) / n
    sd = math.sqrt(sum((v - bias) ** 2 for v in d) / (n - 1))
    k = inputs["k"]
    return {"mae": mae, "rms": math.sqrt(sum(v * v for v in d) / n), "bias": bias, "sd": sd,
            "lo": bias - k * sd, "hi": bias + k * sd, "n": float(n)}
