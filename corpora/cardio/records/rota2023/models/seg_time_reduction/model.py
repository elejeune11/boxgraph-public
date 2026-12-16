# Signed relative change of the segmentation time, deep learning (DL) against active contour (AC),
# at each downsampling factor present in both curves. Times in s; result in percent.


def run(inputs, settings):
    ac = dict(zip(inputs["AC"]["x"], inputs["AC"]["y"]))
    dl = dict(zip(inputs["DL"]["x"], inputs["DL"]["y"]))
    xs = sorted(x for x in ac if x in dl)
    return {"R": {"x": xs, "y": [(dl[x] - ac[x]) / ac[x] * 100.0 for x in xs]}}
