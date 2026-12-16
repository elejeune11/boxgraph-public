def _mean(y):
    return sum(y) / len(y)


def run(inputs, settings):
    return {"mean_Rs": _mean(inputs["Rs"]["y"]),
            "mean_rs": _mean(inputs["rs"]["y"]),
            "mean_ratio": _mean(inputs["ratio"]["y"])}
