# The extremes of a sampled current record: the largest value (inward, positive in the paper's
# convention) and the smallest (outward, negative), taken over the points given.
def run(inputs, settings):
    ys = [y for y in inputs["I"]["y"] if y is not None]
    if not ys:
        raise ValueError("empty curve")
    return {"I_max": max(ys), "I_min": min(ys)}
