# Hodgkin's class 3 in his own words (p. 5, Summary p. 18): axons "which either failed to repeat or
# succeeded only if the current strength was much greater than rheobase". Axons of classes 1 and 2
# repeat at or just above rheobase (class 1 down to about 5-6/sec; for class 2 "it was impossible to
# evoke a single impulse with a current of long duration", p. 12). So a long current above rheobase
# (I_rel > 1) that gives at most one impulse marks class 3. An axon that repeats may be of any class
# (class 3 may repeat at a much greater current, which the paper does not quantify): None.


def run(inputs, settings):
    n, i_rel = inputs["n"], inputs["I_rel"]
    if n is None or i_rel is None or i_rel <= 1:
        return {"cls": None}
    if n <= 1:
        return {"cls": "class 3"}
    return {"cls": None}
