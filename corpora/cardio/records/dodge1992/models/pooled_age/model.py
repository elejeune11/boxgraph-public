# Pool k groups (n_i, mean_i, SD_i) into one sample: size, grand mean and SD (N - 1 denominator).
import math

K = 7


def run(inputs, settings):
    n = [inputs[f"n{i}"] for i in range(1, K + 1)]
    m = [inputs[f"m{i}"] for i in range(1, K + 1)]
    s = [inputs[f"s{i}"] for i in range(1, K + 1)]
    N = sum(n)
    M = sum(a * b for a, b in zip(n, m)) / N
    ss = sum((a - 1) * c**2 for a, c in zip(n, s)) + sum(a * (b - M) ** 2 for a, b in zip(n, m))
    return {"N": N, "mean": M, "sd": math.sqrt(ss / (N - 1))}
