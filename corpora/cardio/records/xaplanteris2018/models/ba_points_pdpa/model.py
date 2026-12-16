# Bland-Altman statistics of the points read from Fig. 4 (Pd/Pa during infusion): each point is one artery, its average m and
# difference d of the duplicate measurements; the pair itself is m + d/2, m - d/2 (in some order: the
# Spearman coefficient and the ICC do not depend on which is first).
import math


def _ranks(v):
    order = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(v):
        j = i
        while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2.0 + 1.0
        i = j + 1
    return r


def _pearson(a, b):
    n = len(a)
    ma, mb = sum(a) / n, sum(b) / n
    sab = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    saa = sum((x - ma) ** 2 for x in a)
    sbb = sum((y - mb) ** 2 for y in b)
    return sab / math.sqrt(saa * sbb)


def run(inputs, settings):
    m = inputs["D"]["x"]
    d = inputs["D"]["y"]
    n = len(d)
    bias = sum(d) / n
    sd = math.sqrt(sum((v - bias) ** 2 for v in d) / (n - 1))
    k = inputs["k"]
    first = [a + b / 2.0 for a, b in zip(m, d)]
    second = [a - b / 2.0 for a, b in zip(m, d)]
    rho = _pearson(_ranks(first), _ranks(second))
    # ICC(3,1), two measurements: (MSR - MSE) / (MSR + MSE), MSR = 2 var(m), MSE = var(d) / 2
    mm = sum(m) / n
    msr = 2.0 * sum((v - mm) ** 2 for v in m) / (n - 1)
    mse = sd ** 2 / 2.0
    icc = (msr - mse) / (msr + mse)
    return {"bias": bias, "sd": sd, "ULA": bias + k * sd, "LLA": bias - k * sd, "rho": rho, "icc": icc}
