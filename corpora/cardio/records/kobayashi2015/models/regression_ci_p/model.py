from scipy import stats


def run(inputs, settings):
    B, SE, df = inputs["B"], inputs["SE"], inputs["df"]
    q = stats.t.ppf(0.975, df)
    return {"lo": B - q * SE, "hi": B + q * SE, "P": float(2.0 * stats.t.sf(abs(B / SE), df))}
