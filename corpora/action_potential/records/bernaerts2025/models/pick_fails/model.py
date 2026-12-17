def pick(x, y, row):
    for r, v in zip(x, y):
        if int(round(r)) == int(row):
            return v
    return None


def run(inputs, settings):
    return {"p": pick(inputs["P"]["x"], inputs["P"]["y"], settings["row"])}
