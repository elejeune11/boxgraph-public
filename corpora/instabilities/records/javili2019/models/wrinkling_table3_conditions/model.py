# Table 3: Eqs. 46-47 with the plane-strain or plane-stress translation of the 3D moduli.
import math


def _crit(R, nu):
    p = (3 - nu) * (1 + nu)
    kh = (12 / (R * p)) ** (1 / 3)
    eps = (3 / (2 * R * p)) ** (2 / 3)
    return eps / (1 - eps), 2 * math.pi / kh


def run(inputs, settings):
    R3, nus, nuf = inputs["Ef_over_Es_3d"], inputs["nu_s3d"], inputs["nu_f3d"]
    R_strain = R3 * (1 - nus**2) / (1 - nuf**2)
    g_strain, l_strain = _crit(R_strain, nus / (1 - nus))
    g_stress, l_stress = _crit(R3, nus)
    return {
        "g_cr_strain": g_strain,
        "g_cr_stress": g_stress,
        "lcr_h_strain": l_strain,
        "lcr_h_stress": l_stress,
        "dg_rel": 100 * (g_stress - g_strain) / g_strain,
        "dg_abs": g_stress - g_strain,
        "dl_rel": 100 * (l_strain - l_stress) / l_stress,
    }
