# The corpus's shared rule for Hodgkin's classes (spikes.excitability_class), applied to the two rates
# the paper prints for one axon: f_onset at the lower current (at or near rheobase) and f_strong at a
# stronger current. Both currents gave repetitive firing, so each counts as repetitive (count 2) and
# only their order matters to the rule. Settings `low` and `high` are the shared defaults. The paper's
# own rule, in its words, is class_by_lowest_rate; this model shows how the shared rule reads the
# same printed rates (question q_class_shared_rule).

from spikes import excitability_class


def run(inputs, settings):
    rates = [inputs["f_onset"], inputs["f_strong"]]
    cls = excitability_class([1.0, 2.0], [2, 2], rates, low=settings["low"], high=settings["high"])
    return {"cls": cls}
