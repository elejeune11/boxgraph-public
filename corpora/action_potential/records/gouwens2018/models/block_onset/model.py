def run(inputs, settings):
    pts = sorted(zip(inputs["f"]["x"], inputs["f"]["y"]))
    k = max(range(len(pts)), key=lambda i: pts[i][1])
    peak = pts[k][1]
    nxt = next(x for x, y in pts[k + 1:] if y < peak / 2)
    return {"last_before": pts[k][0], "first_block": nxt}
