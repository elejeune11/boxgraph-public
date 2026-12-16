def run(inputs, settings):
    # a histogram counts whole cells: each bin read from the figure is rounded to an integer
    return {"N": float(sum(round(y) for y in inputs["n"]["y"]))}
