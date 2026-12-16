# Net charge per area (electronic charges/um^2) over charge per channel (electronic charges)
# gives channels per um^2.


def run(inputs, settings):
    return {"N": inputs["Q"] / inputs["z"]}


def symbolic():
    import sympy as sp
    Q, z = sp.symbols("Q z", positive=True)
    return {"N": Q / z}
