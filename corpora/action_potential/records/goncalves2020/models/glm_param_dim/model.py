# the bias is one scalar parameter next to the filter
def run(inputs, settings):
    return {"theta_dim": inputs["n_filter"] + 1}
