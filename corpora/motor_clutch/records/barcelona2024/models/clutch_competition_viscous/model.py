# Molecular clutch with integrin (RGD) and N-cadherin (HAVDI) clutches competing for actin, on a purely
# viscous substrate (Supplementary Note 1, PDF pp. 27-29; parameters Supplementary Table 1, p. 30).
#
# As the note states it:
#  - nm motors pull an actin bundle; nRGD RGD and nHAVDI HAVDI ligands can bind (clutches).
#  - kon = kont * d (Eq. 1), with the competition correction kont(corrected) = kont * n_own / (nRGD + nHAVDI).
#  - koff(f) = scale * (force curve of ref. 3, Kong 2009, alpha5beta1 catch bond); scale 0.5 for RGD,
#    188 for HAVDI. The curve is not printed: it is passed in as a sum of two exponentials (added inputs).
#  - every engaged clutch sits in parallel on the viscous substrate:
#        Fsub = vu / (1/(neng mu) + vu/(nm Fm)),   v = vu (1 - Fsub/(nm Fm)),   Fsub = neng v mu
#    and Fsub is shared evenly, so each engaged clutch carries f = Fsub/neng = v mu.
#  - reinforcement (integrins only): when an integrin bond unbinds, if the maximum force it reached exceeded
#    Fthreshold, dint += dadd, otherwise dint -= dadd, kept within [dint initial, dintmax].
#  - time step 5 ms, run for 10000 s.
# Because f depends only on the number of engaged clutches, all bound clutches carry the same force at a
# given step; a bond's maximum force exceeds the threshold iff it was bound at some step where f > Fthreshold.
# The state is therefore the counts of bound RGD and HAVDI clutches and how many bound RGD clutches have
# exceeded the threshold, which is exact for this model and fast.
#
# Outputs, averaged over the whole run:
#  - actin_flow: v (nm/s);
#  - adhesion_size: dint x (fraction of RGD ligands bound), in a.u. (numerically, per um^2). The paper does
#    not define its "adhesion size (a.u.)"; this is the definition the same group gives in Oria et al. 2017
#    (Methods: "we multiplied dint by the fraction of bound clutches"). See the record's questions.
import math
import random


def run(inputs, settings):
    p = inputs
    rng = random.Random(int(settings.get("seed", 1)))
    dt = float(settings["dt"])
    n_steps = int(round(float(settings["t_total"]) / dt))

    nm, Fm = p["nm"], p["Fm"] * 1e-12          # N
    vu = p["vu"] * 1e-9                         # m/s
    mu = p["mu"]                                # N s / m per ligand
    nR, nH = int(round(p["nRGD"])), int(round(p["nHAVDI"]))
    dint0, dmax, dadd = p["dint"], p["dintmax"], p["dadd"]
    dcad = p["dcad"]
    Fr = p["Fthreshold"]                        # pN
    a, b, c, d = p["koff_a"], p["koff_b"], p["koff_c"], p["koff_d"]
    sR, sH = p["koffRGD"], p["koffHAVDI"]
    ntot = nR + nH
    kontR = p["kontRGD"] * (nR / ntot if ntot else 0.0)
    kontH = p["kontHAVDI"] * (nH / ntot if ntot else 0.0)
    konH = kontH * dcad
    pon_H = 1.0 - math.exp(-konH * dt)
    nmFm = nm * Fm

    # force per engaged clutch (pN) and actin speed (m/s) for each possible number of engaged clutches
    f_of = [vu * mu * nmFm / (nmFm + n * mu * vu) * 1e12 for n in range(ntot + 1)]
    v_of = [vu * (1.0 - n * f_of[n] * 1e-12 / nmFm) for n in range(ntot + 1)]

    def curve(f):
        return a * math.exp(b * f) + c * math.exp(d * f)

    poffR_of = [1.0 - math.exp(-sR * curve(f) * dt) for f in f_of]
    poffH_of = [1.0 - math.exp(-sH * curve(f) * dt) for f in f_of]

    binom = rng.binomialvariate
    rand = rng.random
    dint = dint0
    bR = bH = exc = 0               # bound RGD, bound HAVDI, bound RGD that have exceeded Fr
    sum_v = 0.0
    sum_adh = 0.0
    cache_dint = None
    pon_R = 0.0
    for _ in range(n_steps):
        n = bR + bH
        if dint != cache_dint:
            pon_R = 1.0 - math.exp(-kontR * dint * dt)
            cache_dint = dint
        # unbinding (bonds present at the start of the step), at the current force
        uR = binom(bR, poffR_of[n]) if bR else 0
        uH = binom(bH, poffH_of[n]) if bH else 0
        # binding of ligands unbound at the start of the step
        gR = binom(nR - bR, pon_R) if (nR - bR) and pon_R > 0.0 else 0
        gH = binom(nH - bH, pon_H) if (nH - bH) and pon_H > 0.0 else 0
        # reinforcement: each unbinding integrin bond, by whether its maximum force exceeded Fr
        if uR:
            nb, ne = bR, exc
            for _k in range(uR):
                if rand() * nb < ne:
                    ne -= 1
                    dint = dint + dadd if dint + dadd < dmax else dmax
                else:
                    dint = dint - dadd if dint - dadd > dint0 else dint0
                nb -= 1
            exc = ne
        bR += gR - uR
        bH += gH - uH
        n = bR + bH
        if f_of[n] > Fr:
            exc = bR
        sum_v += v_of[n]
        sum_adh += dint * bR / nR if nR else 0.0
    return {"actin_flow": sum_v / n_steps * 1e9, "adhesion_size": sum_adh / n_steps}
