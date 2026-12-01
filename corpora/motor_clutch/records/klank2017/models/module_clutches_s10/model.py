# Eq. S10: nc,j+1 = n*c (Nc - sum nc,j - nc,cell)/Nc (no rounding to an integer is printed).


def run(inputs, settings):
    free = inputs["Nc"] - inputs["nc_used"] - inputs["nc_cell"]
    return {"nc_new": inputs["nc_max"] * free / inputs["Nc"]}


def symbolic():
    import sympy as sp
    nc_max, Nc, nc_used, nc_cell = sp.symbols("nc_max Nc nc_used nc_cell", positive=True)
    return {"nc_new": nc_max * (Nc - nc_used - nc_cell) / Nc}
