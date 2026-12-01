"""Not used: Fig. 2(b) is not read (see figures.md). At 110 dpi the dashed black mean-field
curve lies under the red and green simulation curves, and an attempt found the legend box
instead of the curve."""


def read(image, at):
    return [{"x": x, "y": None, "note": "Fig. 2(b) is not read; see figures.md"} for x in at]
