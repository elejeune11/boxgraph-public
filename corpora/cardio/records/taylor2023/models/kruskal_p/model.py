from scipy import stats


# Chi-square approximation of the Kruskal-Wallis H with k - 1 degrees of freedom.
def run(inputs, settings):
    return {"p": float(stats.chi2.sf(inputs["H"], inputs["k"] - 1))}
