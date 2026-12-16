"""Sum of Eq. 2, F_i = C(n, i) f_mut^i f_wt^(n-i), over i = n-2, n-1, n; f_wt = 1 - f_mut."""

from math import comb


def run(inputs, settings):
    n = int(round(inputs["n"]))
    fm = inputs["fmut"]
    fw = 1.0 - fm
    return {"F_tail": sum(comb(n, i) * fm**i * fw ** (n - i) for i in range(n - 2, n + 1))}
