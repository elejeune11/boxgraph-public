from scipy import stats


def run(inputs, settings):
    # k1 of n1 and k2 of n2 patients have the characteristic; Pearson chi-square, 1 df, no Yates correction
    k1, n1, k2, n2 = inputs["k1"], inputs["n1"], inputs["k2"], inputs["n2"]
    table = [[k1, n1 - k1], [k2, n2 - k2]]
    n = n1 + n2
    rows = [n1, n2]
    cols = [k1 + k2, n - k1 - k2]
    chi2 = 0.0
    for i in range(2):
        for j in range(2):
            e = rows[i] * cols[j] / n
            chi2 += (table[i][j] - e) ** 2 / e
    return {"P": float(stats.chi2.sf(chi2, 1))}
