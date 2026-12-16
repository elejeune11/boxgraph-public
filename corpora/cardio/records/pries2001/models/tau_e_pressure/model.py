# tau_e(P) = 100 - 86 exp{-5000 [log(log P)]^5.4}, P in mmHg, tau_e in dyn/cm2.
# "log" is read as log10 (added reading, see questions). For 1 < P < 10 mmHg, log(log P) is negative
# and the real 5.4th power is not defined; the sign is kept (odd extension) there.
import math


def run(inputs, settings):
    P = inputs["P"]
    u = math.log10(math.log10(P))
    p = math.copysign(abs(u) ** 5.4, u)
    return {"tau_e": 100.0 - 86.0 * math.exp(-5000.0 * p)}
