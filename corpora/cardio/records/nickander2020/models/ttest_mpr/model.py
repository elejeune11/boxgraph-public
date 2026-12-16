"""Two-sided P of an unpaired t test from group summaries: Student (pooled variance) and Welch."""
from scipy import stats


def run(inputs, settings):
    a = [inputs[s] for s in ("m1", "s1", "n1", "m2", "s2", "n2")]
    ps = stats.ttest_ind_from_stats(*a, equal_var=True).pvalue
    pw = stats.ttest_ind_from_stats(*a, equal_var=False).pvalue
    return {"P_student": float(ps), "P_welch": float(pw)}
