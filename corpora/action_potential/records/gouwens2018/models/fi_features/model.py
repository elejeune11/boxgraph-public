from spikes import fi_slope, rheobase


def run(inputs, settings):
    # firing rates over a 1 s step are whole spikes per second: a rate at or below zero_rate (0.5) counts as
    # zero, i.e. no spike and no repetitive firing at that step. Rheobase and slope are the corpus's shared
    # definitions (spikes.rheobase, spikes.fi_slope), which are the paper's: the smallest step that fires, and
    # the least-squares line through the non-zero part of the f-I curve.
    z = settings.get("zero_rate", 0.5)
    pts = sorted(zip(inputs["f"]["x"], inputs["f"]["y"]))
    currents = [x for x, _ in pts]
    counts = [1 if y > z else 0 for _, y in pts]
    rates = [y if y > z else None for _, y in pts]
    return {"rheobase": rheobase(currents, counts), "slope": fi_slope(currents, rates)}
