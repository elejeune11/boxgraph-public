from scipy import stats


def run(inputs, settings):
    m = [inputs[f"m{i}"] for i in range(1, 5)]
    s = [inputs[f"s{i}"] for i in range(1, 5)]
    n = [inputs[f"n{i}"] for i in range(1, 5)]
    N, k = sum(n), 4
    g = sum(ni * mi for ni, mi in zip(n, m)) / N
    between = sum(ni * (mi - g) ** 2 for ni, mi in zip(n, m)) / (k - 1)
    within = sum((ni - 1) * si**2 for ni, si in zip(n, s)) / (N - k)
    return {"P": float(stats.f.sf(between / within, k - 1, N - k))}
