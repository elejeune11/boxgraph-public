# Mean difference of two curves at the x values both have.


def run(inputs, settings):
    a = dict(zip(inputs["with_reg"]["x"], inputs["with_reg"]["y"]))
    b = dict(zip(inputs["without_reg"]["x"], inputs["without_reg"]["y"]))
    xs = sorted(set(a) & set(b))
    return {"increase": sum(a[x] - b[x] for x in xs) / len(xs)}
