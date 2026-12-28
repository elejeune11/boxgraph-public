# The size of the test current after a conditioning pulse relative to the test pulse alone.
# The ratio does not depend on the scale of the currents.


def run(inputs, settings):
    return {"ratio": inputs["with_pulse"] / inputs["without"]}


def symbolic():
    import sympy as sp
    with_pulse, without = sp.symbols("with_pulse without", positive=True)
    return {"ratio": with_pulse / without}
