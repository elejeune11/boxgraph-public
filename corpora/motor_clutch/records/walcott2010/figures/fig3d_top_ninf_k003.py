# Not used by any reading (no entry in figures.yaml). The thin n_sf^inf line for k_to tau = 0.03 in Fig. 3D (top)
# runs under the k_to tau = 0.03 markers and its fitted curve over its whole length, and no column was found where it
# is clear; see figures.md. Kept only because this job could not delete files; safe to remove.


def read(image, at):
    return [{"x": float(x), "y": None, "note": "the 0.03 line is hidden under markers"} for x in at]
