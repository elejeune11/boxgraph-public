import math


def run(inputs, settings):
    Ai, b, A0, N = inputs["Ainf"], inputs["b"], inputs["A0"], inputs["Nin"]
    u = N - A0 * b
    A = (math.sqrt(4 * Ai * b * N + u * u) - u) / (2 * b)
    return {"density": N / A}
