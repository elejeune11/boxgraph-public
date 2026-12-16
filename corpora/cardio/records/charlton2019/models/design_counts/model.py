def run(inputs, settings):
    per_age = inputs["levels"] ** inputs["props"]
    total = inputs["ages"] * per_age
    return {"per_age": per_age, "total": total, "plausible": total - inputs["implausible"]}


def symbolic():
    import sympy as sp
    levels, props, ages, implausible = sp.symbols("levels props ages implausible", positive=True)
    per_age = levels ** props
    return {"per_age": per_age, "total": ages * per_age, "plausible": ages * per_age - implausible}
