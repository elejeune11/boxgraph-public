# Pearson chi-square without continuity correction, and two-sided Fisher exact test, for a 2x2 table
from scipy import stats


def run(inputs, settings):
    k1, n1, k2, n2 = (int(round(inputs[s])) for s in ("k1", "n1", "k2", "n2"))
    table = [[k1, n1 - k1], [k2, n2 - k2]]
    p_chi2 = stats.chi2_contingency(table, correction=False).pvalue
    p_fisher = stats.fisher_exact(table).pvalue
    return {"P_chi2": float(p_chi2), "P_fisher": float(p_fisher)}
