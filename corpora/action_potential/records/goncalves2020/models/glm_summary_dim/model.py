# the spike count N is one scalar summary feature next to the STA
def run(inputs, settings):
    return {"x_dim": inputs["n_sta"] + 1}
