# Medians of the without-catheter (x) and with-catheter (y) values of the segments read from Fig. 5.
import statistics


def run(inputs, settings):
    return {"without": statistics.median(inputs["P"]["x"]), "with": statistics.median(inputs["P"]["y"])}
