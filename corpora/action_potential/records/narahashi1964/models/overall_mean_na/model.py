# Unweighted mean of the per-concentration means.
def run(inputs, settings):
    ys = inputs["means"]["y"]
    return {"overall": sum(ys) / len(ys)}
