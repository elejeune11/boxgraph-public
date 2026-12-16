import math


# Two-tailed normal p value: p = 2 (1 - Phi(|z|)) = erfc(|z| / sqrt 2).
def run(inputs, settings):
    return {"p": math.erfc(abs(inputs["z"]) / math.sqrt(2.0))}
