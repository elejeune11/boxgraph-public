# Reconstructed: the shear-corrected buckling load of Timoshenko and Gere (Ref. 5), which the paper
# cites for its Table 10 column "Ref. [5]" without printing the formula:
#   P = P_E / (1 + P_E / (k G A)),  in lambda = P L^2/EI:  lambda = lamE / (1 + lamE / (k beta^2 / (2 (1 + nu))))
# since k G A L^2 / EI = k (E / (2 (1 + nu))) A L^2 / (E A r^2) = k beta^2 / (2 (1 + nu)).


def run(inputs, settings):
    lamE, beta, nu, k = inputs["lamE"], inputs["beta"], inputs["nu"], inputs["kappa"]
    s = k * beta**2 / (2 * (1 + nu))
    return {"lamL": lamE / (1 + lamE / s)}


def symbolic():
    import sympy as sp
    lamE, beta, nu, kappa = sp.symbols("lamE beta nu kappa", positive=True)
    return {"lamL": lamE / (1 + lamE / (kappa * beta**2 / (2 * (1 + nu))))}
