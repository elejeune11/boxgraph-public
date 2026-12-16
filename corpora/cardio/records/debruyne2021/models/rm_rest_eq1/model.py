# Eq. 1: R = Pa,rest / Qrest; mmHg / (mL/min) -> mmHg/(L/min) (Wood units) is a factor 1000.


def run(inputs, settings):
    return {"R": inputs["Pa_rest"] / inputs["Qrest"] * 1000.0}


def symbolic():
    import sympy as sp
    Pa_rest, Qrest = sp.symbols("Pa_rest Qrest", positive=True)
    return {"R": Pa_rest / Qrest * 1000}
