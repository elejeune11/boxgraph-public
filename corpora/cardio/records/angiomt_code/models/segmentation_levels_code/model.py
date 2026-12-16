# Port of AngioMT_Main.m lines 43-56 (our code): the grayscale level written into im2 for each labelled region.
# k = 0: label 0, the background (line 50); k = 1: a label not among labels_inlet, i.e. not touching the first or
# last image column (line 54); k = 2: a label among labels_inlet (line 52).


def run(inputs, settings):
    k = int(round(inputs["k"]))
    if k == 0:
        g = 0.0  # im2(L==labels(i)) = 0
    elif k == 2:
        g = 1.0  # sum(ismember(labels_inlet,labels(i))) == 1
    elif k == 1:
        g = 0.5  # sum(ismember(labels_inlet,labels(i))) == 0
    else:
        raise ValueError("the code has only three kinds of region")
    return {"g": g}
