import math

from scipy import stats


def run(inputs, settings):
    d = inputs["delta"] / inputs["sd"]
    a = inputs["alpha"] / 100.0
    target = inputs["power"] / 100.0
    r = inputs["r"]  # n2 = r n1
    n1 = 2
    while n1 < 100000:
        n2 = r * n1
        df = n1 + n2 - 2
        ncp = d / math.sqrt(1 / n1 + 1 / n2)
        crit = stats.t.ppf(1 - a / 2, df)
        pw = stats.nct.sf(crit, df, ncp) + stats.nct.cdf(-crit, df, ncp)
        if pw >= target:
            break
        n1 += 1
    return {"N": float(n1 + math.ceil(r * n1))}
