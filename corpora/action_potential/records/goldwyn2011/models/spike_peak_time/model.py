# Time of the (single) spike's peak in a voltage trace, by the corpus's shared spike_peaks: a spike is an
# upward crossing of `threshold` after the trace has been below threshold - hysteresis. The trace of Fig. 1A
# has its rest at 0 mV, so the shared default threshold of 0 mV is replaced by 50 mV (half the spike's
# height) and the hysteresis widened to 40 mV, so that the noisy subthreshold trace is not counted.
from spikes import spike_peaks


def run(inputs, settings):
    x, y = inputs["V"]["x"], inputs["V"]["y"]
    p = spike_peaks(x, y, threshold=float(settings["threshold"]), hysteresis=float(settings["hysteresis"]))
    return {"t_spike": float(x[p[0]]) if p else None}
