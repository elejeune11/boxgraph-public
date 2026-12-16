# Shares of the reference-state network: counts in, percentages out.


def run(inputs, settings):
    N, nn = inputs["N"], inputs["n_nonflowing"]
    nf = N - nn
    return {"n_flowing": nf, "frac_nonflowing": 100.0 * nn / N, "frac_flowing": 100.0 * nf / N,
            "capacity": 100.0 * nn / nf}
