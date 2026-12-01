# Motor-clutch model of the STAR Methods ("Motor-Clutch Model Simulations", Eqs. 6-7, and
# "Simulation of Microtubule Mechanics", Eqs. 8-10), simulated by the direct SSA, as printed.
#
# This file holds the engine for all four motor-clutch models of the record:
#   mc_ssa            Eqs. 6-7 and the Chan-Odde rules, event selection exactly as printed (Eq. 7)
#   mc_ssa_scaled     variant: Eq. 7 with URN2 scaled by the summed rate
#   mt_mc_ssa         Eqs. 6-10 with microtubule cross-linkers, Eq. 7 as printed
#   mt_mc_ssa_scaled  variant of mt_mc_ssa, Eq. 7 scaled
# The variants load `simulate` from here; this model's own run() uses the printed selection.
#
# Rules (Methods, p. e4-e5): free clutches bind at kon; an engaged clutch unbinds at
# koff exp(F/Fb) (slip bond), F = kc (x_i - x_sub); F-actin flows at
# v = vmotor (1 - (kMT xMT + ksub xsub)/(Fmotor nmotor)) (Eq. 8; kMT xMT = 0 without microtubule);
# engaged clutches and cross-linkers are carried by the flow, v dt per step; after each event the
# substrate and microtubule positions are solved from the force balances, Eqs. 9 and 10 (Eq. 10's
# denominator uses kclutch, as printed). A clutch binds unstretched, at the current spring position.
# Event time Eq. 6, dt = -ln(URN1)/sum k_i, over every possible event (clutches and cross-linkers).
# Units: nm, pN, s. Retrograde direction positive.
#
# Speed: every engaged link moves with the same F-actin, so its position is b_i + D, with D the
# F-actin displacement since the start and b_i fixed at binding. Then the summed off-rate of an
# ensemble is koff exp(c (B0 + D - x_spring)) sum_i exp(c (b_i - B0)), c = k_link/Fb, and the
# sum is kept in a Fenwick tree, so an event costs O(log n) instead of O(n). Exactly the same
# process as updating every clutch's position each step.
import math
import random


class _Fenwick:
    def __init__(self, n):
        self.n = n
        self.t = [0.0] * (n + 1)
        self.top = 1 << (n.bit_length() - 1) if n > 0 else 0

    def build(self, w):
        n = self.n
        t = [0.0] + list(w)
        for i in range(1, n + 1):
            j = i + (i & -i)
            if j <= n:
                t[j] += t[i]
        self.t = t

    def add(self, i, d):  # i is 0-based
        i += 1
        t, n = self.t, self.n
        while i <= n:
            t[i] += d
            i += i & -i

    def find(self, target):
        """Smallest 0-based index whose prefix sum exceeds target."""
        pos, step, t, n = 0, self.top, self.t, self.n
        while step:
            nxt = pos + step
            if nxt <= n and t[nxt] <= target:
                pos = nxt
                target -= t[nxt]
            step >>= 1
        return pos  # 0-based index = pos (prefix of pos elements <= target)


class _Ensemble:
    """n links (clutches or cross-linkers) between the F-actin and one spring (substrate or
    microtubule) of stiffness K."""

    def __init__(self, n, kon, koff, Fb, klink, K, kden):
        self.n, self.kon, self.koff, self.Fb, self.kl, self.K, self.kden = n, kon, koff, Fb, klink, K, kden
        self.c = klink / Fb
        self.bound = [False] * n
        self.b = [0.0] * n
        self.w = [0.0] * n
        self.tree = _Fenwick(n)
        self.S = 0.0
        self.free = list(range(n))
        self.pos = list(range(n))  # index of link i in self.free
        self.nb = 0
        self.sumb = 0.0
        self.B0 = 0.0
        self.wmax = 0.0  # largest weight added since the last exact rebuild
        self.x = 0.0  # spring position

    def rebuild(self):
        """Exact sums again, with the reference B0 at the most stretched engaged link, so the
        largest weight is 1 (rounding residue of removed weights is then cleared, and the
        remaining weights keep their full relative precision)."""
        bs = [bi for bi, bd in zip(self.b, self.bound) if bd]
        if bs:
            self.B0 = max(bs)
        c, B0 = self.c, self.B0
        self.w = [math.exp(max(c * (bi - B0), -745.0)) if bd else 0.0
                  for bi, bd in zip(self.b, self.bound)]
        self.tree.build(self.w)
        self.S = math.fsum(self.w)
        self.wmax = 1.0 if bs else 0.0
        self.sumb = math.fsum(bs)

    def off_scale(self, D):
        """koff exp(c (B0 + D - x)): multiplies a weight to give the off-rate."""
        return self.koff * math.exp(min(self.c * (self.B0 + D - self.x), 700.0))

    def rate_of(self, i, D):
        if self.bound[i]:
            return self.koff * math.exp(min(self.c * (self.b[i] + D - self.x), 700.0))
        return self.kon

    def bind(self, i, D):
        bi = self.x - D
        self.b[i] = bi
        self.bound[i] = True
        self._remove_free(i)
        self.nb += 1
        if self.nb == 1:  # the only engaged link: it is the reference
            self.B0 = bi
            self.w[i] = 1.0
            self.tree.add(i, 1.0)
            self.S = 1.0
            self.wmax = 1.0
            self.sumb = bi
            return
        e = self.c * (bi - self.B0)
        if e > 30.0 or e < -600.0:
            self.rebuild()
            return
        wi = math.exp(e)
        self.w[i] = wi
        self.tree.add(i, wi)
        self.S += wi
        if wi > self.wmax:
            self.wmax = wi
        self.sumb += bi

    def unbind(self, i):
        wi = self.w[i]
        self.tree.add(i, -wi)
        self.S -= wi
        self.sumb -= self.b[i]
        self.w[i] = 0.0
        self.bound[i] = False
        self.nb -= 1
        self.pos[i] = len(self.free)
        self.free.append(i)
        if self.nb == 0:
            self.S = 0.0
            self.sumb = 0.0
            self.wmax = 0.0
            self.tree.build(self.w)
        elif self.S < 1e-6 * self.wmax:
            # the remaining weights are small against what has passed through the sums: their
            # rounding residue would no longer be negligible
            self.rebuild()

    def _remove_free(self, i):
        p = self.pos[i]
        last = self.free.pop()
        if last != i:
            self.free[p] = last
            self.pos[last] = p

    def balance(self, D):
        """Eq. 9 / Eq. 10: x = k_link sum x_j / (K + n_engaged k_den)."""
        if self.nb == 0:
            self.x = 0.0
        else:
            self.x = self.kl * (self.sumb + self.nb * D) / (self.K + self.nb * self.kden)

    def pick_bound(self, target):
        """The engaged link whose cumulative weight passes target (weights in index order)."""
        i = self.tree.find(target)
        if i >= self.n or not self.bound[i]:
            # rounding in the tree: take the nearest engaged link at or below i
            j = min(i, self.n - 1)
            while j >= 0 and not self.bound[j]:
                j -= 1
            if j < 0:
                j = next(k for k in range(self.n) if self.bound[k])
            i = j
        return i


def simulate(inputs, settings, select="printed", microtubule=False):
    nm, Fm, vm = inputs["nm"], inputs["Fm"], inputs["vm"]
    ens = [_Ensemble(int(round(inputs["nc"])), inputs["kon"], inputs["koff"], inputs["Fb"],
                     inputs["kc"], inputs["ksub"], inputs["kc"])]
    if microtubule:
        ens.append(_Ensemble(int(round(inputs["nx"])), inputs["kon_x"], inputs["koff_x"], inputs["Fb_x"],
                             inputs["kx"], inputs["kMT"], inputs["kc"]))  # Eq. 10: kclutch below
    sub = ens[0]
    n_events = int(round(float(settings["n_events"])))
    rng = random.Random(int(settings["seed"]))
    Fstall = nm * Fm
    D = 0.0
    t = 0.0
    v_int = F_int = M_int = n_int = 0.0
    rebuild_every = 20000
    log = math.log
    for ev in range(n_events):
        if ev and ev % rebuild_every == 0:
            for e in ens:
                if e.nb:
                    e.rebuild()
        # rates of every possible event (Eq. 6), from the state at the start of the step
        parts = []
        R = 0.0
        for e in ens:
            rf = e.kon * len(e.free)
            sc = e.off_scale(D) if e.nb else 0.0
            rb = sc * e.S if e.nb else 0.0
            parts.append((rf, rb, sc))
            R += rf + rb
        if not R > 0.0:
            raise RuntimeError(f"summed rate {R} at event {ev}")
        u1 = rng.random()
        u2 = rng.random()
        dt = -log(1.0 - u1) / R  # Eq. 6 (1 - u1 in (0, 1], same distribution as URN1)
        Fs = sub.K * sub.x
        Fmt = ens[1].K * ens[1].x if microtubule else 0.0
        v = vm * (1.0 - (Fmt + Fs) / Fstall)  # Eq. 8 (Chan-Odde force-velocity without microtubule)
        v_int += v * dt
        F_int += Fs * dt
        M_int += Fmt * dt
        n_int += sub.nb * dt
        t += dt
        # select and execute the event (Eq. 7), then carry the engaged links (the new one too) by
        # the flow, then the force balances: the order of Bangasser et al. 2013's algorithm
        # (steps 4-7), which the Methods say the simulations follow. Events are ordered: links
        # 1..n of the substrate ensemble, then cross-linkers 1..n.
        if select == "printed":
            # Eq. 7 as printed: sum_{i<j} k_i < URN2 < sum_{i<=j} k_i, URN2 uniform on (0, 1)
            acc = 0.0
            hit = None
            for e in ens:
                for i in range(e.n):
                    acc += e.rate_of(i, D)
                    if acc > u2:
                        hit = (e, i)
                        break
                if hit:
                    break
            if hit is not None:  # else URN2 is above the summed rates: no event satisfies Eq. 7
                e, i = hit
                if e.bound[i]:
                    e.unbind(i)
                else:
                    e.bind(i, D)
        else:
            # corrected: URN2 * sum k_i
            target = u2 * R
            for e, (rf, rb, sc) in zip(ens, parts):
                if target < rf + rb:
                    # within this ensemble, links in index order; for speed the free links (equal
                    # rates) are taken before the engaged ones, which is the same distribution
                    if target < rf:
                        i = e.free[min(int(target / e.kon), len(e.free) - 1)]
                        e.bind(i, D)
                    else:
                        i = e.pick_bound((target - rf) / sc)
                        e.unbind(i)
                    break
                target -= rf + rb
            else:  # rounding at the top end: the last engaged link
                e = ens[-1] if ens[-1].nb else ens[0]
                if e.nb:
                    e.unbind(e.pick_bound(e.S * (1 - 1e-12)))
        D += v * dt  # engaged links carried by the flow
        for e in ens:
            e.balance(D)
    T = t if t > 0 else 1.0
    out = {"F_trac": F_int / T, "v_flow": v_int / T, "n_eng": n_int / T, "t_sim": t}
    if microtubule:
        out["F_MT"] = M_int / T
    return out


def run(inputs, settings):
    r = simulate(inputs, settings, select="printed")
    return {"F_trac": r["F_trac"], "v_flow": r["v_flow"]}
