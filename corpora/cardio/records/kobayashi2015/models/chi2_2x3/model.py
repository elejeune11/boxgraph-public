from scipy import stats


def run(inputs, settings):
    t = [[inputs["a1"], inputs["b1"], inputs["c1"]], [inputs["a2"], inputs["b2"], inputs["c2"]]]
    return {"P": float(stats.chi2_contingency(t, correction=False).pvalue)}
