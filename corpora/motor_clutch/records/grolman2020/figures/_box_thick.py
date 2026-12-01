"""The shared box-chart reader (_box.py) for panels whose x axis line is drawn with an anti-aliased
lower half (SI Figs. S21 top row, S24, S25): there every column just under the axis has a short
dark run, so _box.py's category-tick search (runs of 3 to 60 rows) merges the whole axis into one
group and finds no ticks.  Here the category ticks are taken as the runs under the axis at least
`min_len` rows long (a category tick is 20-30 rows at 1200 dpi; the anti-aliased band is about 5),
each at most 14 columns wide.  Everything else is _box.py unchanged."""
import importlib.util
from pathlib import Path


def load(min_len=12):
    spec = importlib.util.spec_from_file_location("grolman2020_box", Path(__file__).with_name("_box.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    orig = mod.calibrate

    def calibrate(im, axis, right_limit, labels, scale="linear", tick_cap=None):
        cal = orig(im, axis, right_limit, labels, scale, tick_cap)
        d = mod._dark(im)
        H = d.shape[0]
        # the axis line's rows: from x_row down while the row is dark across most of the axis
        r = int(cal["x_row"])
        c0, c1 = cal["ax_col"] + 5, cal["x_end"] - 5
        while r + 1 < H and d[r + 1, c0:c1].mean() > 0.6:
            r += 1
        lx = {c: mod._run_from(d[r + 1:, c]) for c in range(cal["ax_col"] + 1, cal["x_end"])}
        cats = []
        for g in mod._groups([c for c, n in lx.items() if min_len <= n <= 80]):
            if len(g) <= 14:
                cats.append((g[0] + g[-1]) / 2 + 0.5)
        cal["cats"] = cats
        cal["axis_bottom_row"] = r
        return cal

    mod.calibrate = calibrate
    return mod


def read(im, labels, picks, scale="linear", min_len=12, **kw):
    return load(min_len).read(im, labels, picks, scale=scale, **kw)
