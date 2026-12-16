def run(inputs, settings):
    f0 = inputs["f0"]
    return {"cls": "class 1" if f0 < 10 else "class 2" if f0 > 20 else None}
