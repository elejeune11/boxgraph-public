def run(inputs, settings):
    a = inputs["anodic"]["y"]
    c = inputs["cathodic"]["y"]
    return {"mean_anodic": sum(a) / len(a),
            "mean_cathodic": sum(c) / len(c),
            "mean_both": (sum(a) + sum(c)) / (len(a) + len(c))}
