# Value of a main-artery table column (and of its SD column) at the ordinal settings["at"].


def run(inputs, settings):
    at = int(settings["at"])
    m = {int(round(x)): y for x, y in zip(inputs["M"]["x"], inputs["M"]["y"])}
    s = {int(round(x)): y for x, y in zip(inputs["S"]["x"], inputs["S"]["y"])}
    return {"D": m[at], "SD": s[at]}
