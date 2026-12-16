def run(inputs, settings):
    rest = sum(inputs[f"Cl{i}"] * (inputs[f"Nw{i}"] - inputs[f"Nr{i}"]) for i in range(1, 5))
    return {"Ncap": inputs["Ncap_rca"] + rest}
