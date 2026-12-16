# Passing-Bablok (1983) regression of MRRDoppl (y) on MRRThermo (x), one point per artery as read.


def _median(v):
    v = sorted(v)
    n = len(v)
    return v[n // 2] if n % 2 else 0.5 * (v[n // 2 - 1] + v[n // 2])


def run(inputs, settings):
    x, y = inputs["P"]["x"], inputs["P"]["y"]
    s = []
    for i in range(len(x)):
        for j in range(i + 1, len(x)):
            dx, dy = x[j] - x[i], y[j] - y[i]
            if dx == 0:
                continue
            q = dy / dx
            if q != -1:
                s.append(q)
    s.sort()
    k = sum(1 for q in s if q < -1)
    n = len(s)
    if n % 2:
        b = s[(n + 1) // 2 + k - 1]
    else:
        b = 0.5 * (s[n // 2 + k - 1] + s[n // 2 + k])
    a = _median([yy - b * xx for xx, yy in zip(x, y)])
    return {"a": a, "b": b}
