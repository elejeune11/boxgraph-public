from scipy import stats


# Pearson chi-square on the 2 x 2 table (yes/no by men/women), one degree of freedom, no Yates correction.
def _p(a, b, n1, n2):
    obs = [[a, n1 - a], [b, n2 - b]]
    N = n1 + n2
    col = [a + b, N - a - b]
    row = [n1, n2]
    x2 = sum((obs[i][j] - row[i] * col[j] / N) ** 2 / (row[i] * col[j] / N) for i in range(2) for j in range(2))
    return float(stats.chi2.sf(x2, 1))


def run(inputs, settings):
    a, b = inputs["a"], inputs["b"]
    bmap = dict(zip(b["x"], b["y"]))
    xs = [x for x in a["x"] if x in bmap]
    amap = dict(zip(a["x"], a["y"]))
    return {"p": {"x": xs, "y": [_p(amap[x], bmap[x], inputs["n1"], inputs["n2"]) for x in xs]}}
