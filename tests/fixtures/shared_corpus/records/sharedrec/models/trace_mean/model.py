from traces import time_average  # the corpus's shared code (corpora/<name>/shared/traces.py)


def run(inputs, settings):
    return {"U_mean": time_average(inputs["U"]["x"], inputs["U"]["y"])}
