def run(inputs, settings):
    k = range(1, 5)
    rca = sum(inputs[f"Cr{i}"] * inputs[f"Nr{i}"] for i in k)
    rest = sum(inputs[f"Cl{i}"] * (inputs[f"Nw{i}"] - inputs[f"Nr{i}"]) for i in k)
    return {"Ncap": rca + rest}
