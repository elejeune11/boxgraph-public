# Eq. 42 evaluated for one 3D material under plane strain and under plane stress, via Table 2.
# K/(mu_s k) does not depend on the modulus, so mu_s = 1 and 3D E_s = 2 (1 + nu).


def _k42(E, nu):
    return 2 * E / ((3 - nu) * (1 + nu))


def run(inputs, settings):
    nu = inputs["nu3d"]
    mu = 1.0
    E3 = 2 * mu * (1 + nu)
    E_strain, nu_strain = E3 / (1 - nu**2), nu / (1 - nu)
    K_strain = _k42(E_strain, nu_strain) / mu
    K_stress = _k42(E3, nu) / mu
    return {
        "K_strain_norm": K_strain,
        "K_stress_norm": K_stress,
        "nu_s_strain": nu_strain,
        "deficit": 100 * (1 - K_stress / K_strain),
    }
