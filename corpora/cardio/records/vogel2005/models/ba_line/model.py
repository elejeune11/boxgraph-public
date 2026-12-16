# A horizontal Bland-Altman line: mean + k SD, the same at every x (MBF_PET).


def run(inputs, settings):
    return {"y": inputs["mean"] + float(settings["k"]) * inputs["sd"]}
