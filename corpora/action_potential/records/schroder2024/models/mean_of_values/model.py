# The average of per-component marginal performances (the paper averages Table S7's drift and boundary
# components on p. 7, Table S12's Km and CaL on p. 8, and refers Table S3's marginal performance to Table S1).
# The mean of the per-component means equals the mean over observations of the per-observation average
# when every component is evaluated on the same observations.


def run(inputs, settings):
    y = list(inputs["v"]["y"])
    return {"mean": sum(y) / len(y)}
