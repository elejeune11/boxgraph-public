def run(inputs, settings):
    r = sorted(100.0 * (b - a) / a for a, b in zip(inputs["Eb"]["x"], inputs["Eb"]["y"]))
    m = len(r)
    med = r[m // 2] if m % 2 else 0.5 * (r[m // 2 - 1] + r[m // 2])
    return {"d": med, "n": float(m)}
