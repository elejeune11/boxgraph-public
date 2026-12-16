# The amplitude of the largest inward excursion of a sampled current record (inward negative).
def run(inputs, settings):
    ys = [y for y in inputs["I"]["y"] if y is not None]
    if not ys:
        raise ValueError("empty curve")
    return {"A": -min(ys)}
