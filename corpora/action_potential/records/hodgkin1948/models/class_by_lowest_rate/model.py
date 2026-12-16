# Hodgkin's classes 1 and 2 in his own words (pp. 2, 5, 12-13, 18): class 1 axons repeat over a wide
# range, about 5-150/sec, and give stable low-frequency discharges; class 2 axons give trains of
# 75-150/sec, "were not capable of giving low frequency discharges" and end "without giving
# frequencies lower than about 50/sec" (p. 13). An axon that repeats below about 50/sec is therefore
# class 1; one whose lowest repetition frequency is within 75-150/sec is class 2. Between the two
# bounds the words do not decide (None). This rule cannot give class 3 (failure to repeat); see
# class3_by_failure. The input is the lowest repetition frequency observed for the axon.


def run(inputs, settings):
    f = inputs["f_low"]
    if f is None or f <= 0:
        return {"cls": None}
    if f < settings["class1_below"]:
        return {"cls": "class 1"}
    if f >= settings["class2_from"]:
        return {"cls": "class 2"}
    return {"cls": None}
