def _pooled(*curves):
    ys = [y for c in curves for y in c["y"]]
    return sum(ys) / len(ys)


def run(inputs, settings):
    i = inputs
    return {
        "mean_Cm": _pooled(i["Cm_A_anodic"], i["Cm_A_cathodic"], i["Cm_B_anodic"], i["Cm_B_cathodic"], i["Cm_C"]),
        "mean_Rs": _pooled(i["Rs_A"], i["Rs_C"]),
        "mean_rs": _pooled(i["rs_A"], i["rs_C"]),
        "mean_ratio": _pooled(i["ratio_A"], i["ratio_C"]),
    }
