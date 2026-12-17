# Sum of a histogram's bin counts, each rounded to a whole number of neurons.
def run(inputs, settings):
    return {"n": float(sum(round(v) for v in inputs["counts"]["y"]))}
