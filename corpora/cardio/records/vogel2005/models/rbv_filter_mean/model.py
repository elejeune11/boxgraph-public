# Mean of a filter's plotted rBV values (Fig. 2B), after leaving out the n_excluded highest values
# among the measurements at pump flow <= low_flow_max (ml/min): the paper excludes three measurements
# at "very low flow rates" whose rBV was overestimated, without saying which.


def run(inputs, settings):
    x, y = inputs["rBV"]["x"], inputs["rBV"]["y"]
    n_ex = int(settings["n_excluded"])
    lim = float(settings["low_flow_max"])
    low = sorted([i for i in range(len(x)) if x[i] <= lim], key=lambda i: -y[i])
    drop = set(low[:n_ex])
    keep = [y[i] for i in range(len(y)) if i not in drop]
    return {"mean": sum(keep) / len(keep)}
