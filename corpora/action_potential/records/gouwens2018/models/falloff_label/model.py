def run(inputs, settings):
    # the paper detects block in its simulations as a failure to repolarize (p. 5); only the f-I curve is
    # available here, so the label is read from the curve's falloff by the same half-peak rule as block_onset
    frac = settings.get("falloff_fraction", 0.5)
    pts = sorted(zip(inputs["f"]["x"], inputs["f"]["y"]))
    if len(pts) < 2:
        return {"outcome": None}
    k = max(range(len(pts)), key=lambda i: pts[i][1])
    peak = pts[k][1]
    if peak <= 0:
        return {"outcome": None}
    blocked = any(y < frac * peak for _, y in pts[k + 1:])
    return {"outcome": "depolarization block" if blocked else "sustained firing"}
