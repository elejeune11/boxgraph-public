# Eqs. 31-34, as printed. Q3 keeps only its two printed terms (the O[(F_kappa T)^2] remainder is unstated).
import math


def run(inputs, settings):
    K, beta, Fk, th, T = inputs["Keq"], inputs["beta"], inputs["Fk"], inputs["theta"], inputs["T"]
    L = math.log1p(K)
    b = beta * (1.0 + K) * L * T / ((1.0 + 1.5 * K) * (1.0 + math.cos(th)))
    c = 0.5 * beta * K / (1.0 + 2.0 * K)
    Q1 = 2.0 * math.pi * math.sqrt(-b + math.sqrt(c + b * b))
    d = (1.0 + K) * L / K
    Q2 = 1.0 + 1.0 / T + (K / (1.0 + K)) * T ** (-d)
    Q3 = 1.0 + 2.0 * d * Fk * T
    return {"V": Q2 * Q3 * math.log(T) / Q1}


def symbolic():
    import sympy as sp
    K, beta, th, T = sp.symbols("Keq beta theta T", positive=True)
    Fk = sp.Symbol("Fk", real=True)
    L = sp.log(1 + K)
    b = beta * (1 + K) * L * T / ((1 + sp.Rational(3, 2) * K) * (1 + sp.cos(th)))
    c = sp.Rational(1, 2) * beta * K / (1 + 2 * K)
    Q1 = 2 * sp.pi * sp.sqrt(-b + sp.sqrt(c + b**2))
    d = (1 + K) * L / K
    Q2 = 1 + 1 / T + (K / (1 + K)) * T ** (-d)
    Q3 = 1 + 2 * d * Fk * T
    return {"V": Q2 * Q3 * sp.log(T) / Q1}
