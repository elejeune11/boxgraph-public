# Upper-tail probability of the chi-squared distribution.
from scipy.stats import chi2


def run(inputs, settings):
    return {"P": float(chi2.sf(inputs["chi2"], inputs["df"]))}
