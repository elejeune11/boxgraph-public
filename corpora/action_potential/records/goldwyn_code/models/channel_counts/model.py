# Port of StochasticHH_ObjectOriented.py lines 118-119: NNa = round(area*60), NK = round(area*18), with the
# factors 60 and 18 given as densities per um2 and the area in um2.


def run(inputs, settings):
    return {"N_Na": float(round(inputs["area"] * inputs["rho_na"])),
            "N_K": float(round(inputs["area"] * inputs["rho_k"]))}
