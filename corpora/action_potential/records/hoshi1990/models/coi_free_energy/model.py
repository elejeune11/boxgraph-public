# Free-energy changes (mutant minus wild type) from rate ratios, transition-state picture,
# averaged over the mutants (the paper gives one number for "the deletion mutations").
# R in kcal/(mol K); T in K; rates in 1/s, as curves over the channel position of Fig. 4B.
import math

R_KCAL = 1.987204259e-3


def run(inputs, settings):
    rt = R_KCAL * inputs["T"]
    wt = float(settings["wt_channel"])
    kap = dict(zip(inputs["kappa"]["x"], inputs["kappa"]["y"]))
    lam = dict(zip(inputs["lam"]["x"], inputs["lam"]["y"]))
    kw, lw = kap[wt], lam[wt]
    mutants = sorted(x for x in kap if x != wt and x in lam)
    dI = [rt * math.log((kw / lw) / (kap[m] / lam[m])) for m in mutants]
    dT = [rt * math.log(kw / kap[m]) for m in mutants]
    return {"ddG_I": sum(dI) / len(dI), "ddG_TS": sum(dT) / len(dT)}
