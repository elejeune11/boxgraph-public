def run(inputs, settings):
    p = sorted(zip(inputs["tau"]["x"], inputs["tau"]["y"]))
    return {"tau_short": p[0][1], "tau_long": p[-1][1]}
