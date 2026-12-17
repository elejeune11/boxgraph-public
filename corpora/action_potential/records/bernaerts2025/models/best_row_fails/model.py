# Rows 1..len(rows) of the column are the training approaches; later rows (the prior) are excluded, as the
# Table 1 caption says. A tie for the lowest value gives None (no single best row).


def best_row(x, y, rows):
    vals = [(v, int(round(r))) for r, v in zip(x, y) if 1 <= int(round(r)) <= len(rows)]
    if not vals:
        return None
    lo = min(v for v, _ in vals)
    best = [r for v, r in vals if v == lo]
    return rows[best[0] - 1] if len(best) == 1 else None


def run(inputs, settings):
    return {"best": best_row(inputs["P"]["x"], inputs["P"]["y"], settings["rows"])}
