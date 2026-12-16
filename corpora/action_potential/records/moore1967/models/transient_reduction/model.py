# Depth of the control record's trough below the trough of the record in TTX (inward negative).
def run(inputs, settings):
    a = [y for y in inputs["I_control"]["y"] if y is not None]
    b = [y for y in inputs["I_ttx"]["y"] if y is not None]
    if not a or not b:
        raise ValueError("empty curve")
    return {"dI": min(b) - min(a)}
