# The fold improvements printed on p. 10 ("6-fold speed up (Fig. S2D)", "28-fold improvement" for trees of
# >= 500 terminal segments (Fig. S2E), "up to 5-fold acceleration" (Fig. S2F)) as the ratio of the slower
# structure's mean operation time to the faster one's, at the tree sizes read on both curves.
import statistics


def run(inputs, settings):
    slow = dict(zip(inputs["t_slow"]["x"], inputs["t_slow"]["y"]))
    fast = dict(zip(inputs["t_fast"]["x"], inputs["t_fast"]["y"]))
    x_min = settings.get("x_min", 0)
    xs = sorted(x for x in slow if x in fast and x >= x_min and fast[x] > 0)
    ratios = [slow[x] / fast[x] for x in xs]
    return {"ratio_last": ratios[-1], "ratio_max": max(ratios), "ratio_median": statistics.median(ratios)}
