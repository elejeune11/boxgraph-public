# Akaike ranking of the nine models of Table 1:
# AIC = 2 [(free parameters per model) x (number of data sets) - log(maximum likelihood)];
# the model with the lowest AIC is ranked 1.
def run(inputs, settings):
    n = inputs["n_sets"]
    aic = {m: 2.0 * (inputs[f"k{m}"] * n - inputs[f"LL{m}"]) for m in range(1, 10)}
    order = sorted(aic, key=lambda m: (aic[m], m))
    return {f"rank{m}": float(order.index(m) + 1) for m in range(1, 10)}
