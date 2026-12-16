"""Not used by figures.yaml: a dropped attempt at the thin echo 1 line of Fig. 10 (top).

At the stress peak only one thin line is drawn apart from the thick T2* corrected line, and it cannot be
told from the image whether it is the solid echo 1 or the dotted echo 2 line (figures.md). Safe to delete.
"""


def read(image, at):
    return [{"x": float(v), "y": None, "note": "not read: echo 1 and echo 2 cannot be told apart at the stress peak"}
            for v in at]
