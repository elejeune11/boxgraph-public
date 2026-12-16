def run(inputs, settings):
    n = int(settings.get("n", 4))
    cell = dict(zip([int(round(x)) for x in inputs["M"]["x"]], inputs["M"]["y"]))
    return {"acc": {"x": [float(i) for i in range(1, n + 1)], "y": [cell[n * (i - 1) + i] for i in range(1, n + 1)]}}
