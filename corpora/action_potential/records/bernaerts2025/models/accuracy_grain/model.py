# One test split of 20% of the cells has n_test cells; an accuracy on it is 100 k / n_test for an integer k.
# The model returns the nearest such value to the printed accuracy. The test-set size rounding is a setting
# (ceil, as scikit-learn's train_test_split; 0.2 x 955 = 191 exactly, so floor and round give the same).
import math


def run(inputs, settings):
    raw = inputs["f"] * inputs["n_cells"] / 100.0
    rnd = settings.get("rounding", "ceil")
    n = math.ceil(raw - 1e-9) if rnd == "ceil" else (math.floor(raw + 1e-9) if rnd == "floor" else round(raw))
    return {"A_k": 100.0 * round(inputs["A"] * n / 100.0) / n}
