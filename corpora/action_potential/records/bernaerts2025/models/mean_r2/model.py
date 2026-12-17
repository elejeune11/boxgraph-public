def run(inputs, settings):
    y = [v for v in inputs["R2"]["y"] if v is not None]
    return {"R2_multi": sum(y) / len(y) if y else None}
