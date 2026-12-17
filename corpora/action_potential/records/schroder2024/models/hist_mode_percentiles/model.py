# Mode and 5% / 95% percentiles of a histogram given as bar centres and heights (contiguous, equal widths).


def _percentile(xs, hs, w, q):
    tot = sum(hs)
    target = q * tot
    acc = 0.0
    for x, h in zip(xs, hs):
        if acc + h >= target and h > 0:
            return x - w / 2 + w * (target - acc) / h
        acc += h
    return xs[-1] + w / 2


def run(inputs, settings):
    pts = sorted(zip(inputs["h"]["x"], inputs["h"]["y"]))
    xs = [p[0] for p in pts]
    hs = [max(0.0, p[1]) for p in pts]
    w = min(b - a for a, b in zip(xs, xs[1:]))
    mode = xs[max(range(len(hs)), key=lambda i: hs[i])]
    return {"mode": mode, "p05": _percentile(xs, hs, w, 0.05), "p95": _percentile(xs, hs, w, 0.95)}
