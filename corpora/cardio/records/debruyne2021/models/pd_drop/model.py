def run(inputs, settings):
    return {"dPd": inputs["Pd_rest"] - inputs["Pd_hyper"]}
