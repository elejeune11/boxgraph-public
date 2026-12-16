def run(inputs, settings):
    sbp = dict(zip(inputs["SBP"]["x"], inputs["SBP"]["y"]))
    dbp = dict(zip(inputs["DBP"]["x"], inputs["DBP"]["y"]))
    xs = sorted(x for x in sbp if x in dbp)
    return {"PP": {"x": xs, "y": [sbp[x] - dbp[x] for x in xs]}}
