import math


# Combine two groups' n, mean and sample SD into the whole sample's n, mean and sample SD.
def run(inputs, settings):
    n1, m1, s1 = inputs["n1"], inputs["m1"], inputs["s1"]
    n2, m2, s2 = inputs["n2"], inputs["m2"], inputs["s2"]
    N = n1 + n2
    m = (n1 * m1 + n2 * m2) / N
    ss = (n1 - 1) * s1**2 + (n2 - 1) * s2**2 + n1 * (m1 - m) ** 2 + n2 * (m2 - m) ** 2
    return {"N": N, "m": m, "s": math.sqrt(ss / (N - 1))}
