# Reconstructed representative-segment network: upstream artery, large arteriole (LA), small
# arteriole (SA) and a lumped downstream fixed resistance (capillaries, venules, veins) in series,
# from the arterial pressure to an outlet pressure P_out. The paper's own network (its Ref. 1)
# is not given; this stand-in uses only what the paper states:
#  - control state: arterial pressure P_c, control drops dP_art, dP_LA, dP_SA; activation A_c;
#    wall shear stress tau_c in LA and SA; the segment pressure is its midpoint pressure;
#  - LA and SA obey Eqs. 1-4 and 7, with Laplace T = P D/2;
#  - the responses not active are held at their control values (p. 3): the metabolic term
#    Cmeta S_CR always; with shear = False also tau_wall.
# This copy holds the activation of LA and SA constant at A_fixed (Fig. 2B, Table 3 column 1).
# Added: Poiseuille resistance with a fixed viscosity, R ~ D^-4; tau_wall ~ D dP (fixed length).
# The steady state at each pressure is approached dynamically (time constants tau_d, tau_a),
# starting from the control state and integrating for t_settle.
# Units: pressures mmHg, D um, tensions dyn/cm, tau dyn/cm^2; flows relative to control.
import math

from scipy.integrate import solve_ivp

MMHG = 1333.224


def _tens(D, p):
    x = D / p["D0"]
    tp = p["Cpass"] * math.exp(min(p["Cpass1"] * (x - 1.0), 60.0))
    tm = p["Cact"] * math.exp(-(((x - p["Cact1"]) / p["Cact2"]) ** 2))
    return tp, tm


def _stable(P, A, p):
    n = 6000
    grid = [p["D0"] * (0.01 + 3.0 * i / n) for i in range(n + 1)]
    f = [P * MMHG * D * 1e-4 / 2.0 - sum(w * t for w, t in zip((1.0, A), _tens(D, p))) for D in grid]
    for i in range(n):
        if f[i] > 0 >= f[i + 1]:
            return 0.5 * (grid[i] + grid[i + 1])
    raise ValueError("no stable control diameter")


def _seg(inputs, pre):
    keys = ("Cmyo", "Cshear", "Ctone2", "Cpass", "Cpass1", "Cact", "Cact1", "Cact2", "D0")
    return {k: inputs[pre + k] for k in keys if pre + k in inputs}


class _Net:
    def __init__(self, inputs, settings, constant_A=None, shear=True):
        self.s = settings
        self.constA = constant_A
        self.shear = shear
        i = inputs
        self.Pc, self.Pout = i["P_c"], i["P_out"]
        self.segs = [_seg(i, "LA_"), _seg(i, "SA_")]
        self.Ra = i["dP_art"]
        self.Rc = [i["dP_LA"], i["dP_SA"]]
        self.Rd = i["P_c"] - i["P_out"] - i["dP_art"] - i["dP_LA"] - i["dP_SA"]
        if self.Rd <= 0:
            raise ValueError("outlet pressure leaves no downstream pressure drop")
        Ac = i["A_c"]
        Pm = [self.Pc - self.Ra - self.Rc[0] / 2.0, self.Pc - self.Ra - self.Rc[0] - self.Rc[1] / 2.0]
        self.Dc = [_stable(Pm[k], Ac, self.segs[k]) for k in range(2)]
        self.Tc = [Pm[k] * MMHG * self.Dc[k] * 1e-4 / 2.0 for k in range(2)]
        self.tauc = [i["tau_LA"], i["tau_SA"]]
        Sc = math.log(Ac / (1.0 - Ac))
        self.meta = []
        for k in range(2):
            p = self.segs[k]
            if "Cmyo" in p:  # Eq. 7 with Stone = Sc in the control state fixes Cmeta S_CR
                self.meta.append(p["Cmyo"] * self.Tc[k] - p["Cshear"] * self.tauc[k] + p["Ctone2"] - Sc)
            else:
                self.meta.append(None)
        self.Ac = Ac

    def state(self, y, Pin):
        R = [self.Rc[k] * (self.Dc[k] / y[k]) ** 4 for k in range(2)]
        Q = (Pin - self.Pout) / (self.Ra + R[0] + R[1] + self.Rd)
        Pm = [Pin - Q * self.Ra - Q * R[0] / 2.0, Pin - Q * (self.Ra + R[0]) - Q * R[1] / 2.0]
        return R, Q, Pm

    def rhs(self, y, Pin):
        R, Q, Pm = self.state(y, Pin)
        out_d, out_a = [], []
        for k in range(2):
            p, d = self.segs[k], max(y[k], 1e-3)
            T = Pm[k] * MMHG * d * 1e-4 / 2.0
            tp, tm = _tens(d, p)
            if self.constA is not None:
                a, da = self.constA, 0.0
            else:
                a = y[2 + k]
                tau = self.tauc[k] * (Q * R[k] / self.Rc[k]) * (d / self.Dc[k]) if self.shear else self.tauc[k]
                S = p["Cmyo"] * T - p["Cshear"] * tau - self.meta[k] + p["Ctone2"]
                da = (1.0 / (1.0 + math.exp(-max(min(S, 50.0), -50.0))) - a) / self.s["tau_a"]
            out_d.append(self.Dc[k] / (self.s["tau_d"] * self.Tc[k]) * (T - tp - a * tm))
            out_a.append(da)
        return out_d + out_a

    def settle(self, y, Pin):
        sol = solve_ivp(lambda t, v: self.rhs(v, Pin), (0.0, self.s["t_settle"]), y,
                        method="LSODA", rtol=1e-9, atol=1e-10)
        return [float(v) for v in sol.y[:, -1]]

    def flow(self, P_target):
        # each arterial pressure is applied to the control state and the dynamics run to rest
        y = self.settle([self.Dc[0], self.Dc[1], self.Ac, self.Ac], P_target)
        return self.state(y, P_target)[1]


def run(inputs, settings):
    s = {"tau_d": 1.0, "tau_a": 1.0, "t_settle": 200.0}
    s.update(settings or {})
    net = _Net(inputs, s, constant_A=inputs["A_fixed"], shear=False)
    Qc = (inputs["P_c"] - inputs["P_out"]) / (net.Ra + net.Rc[0] + net.Rc[1] + net.Rd)
    q_hi, q_lo = net.flow(inputs["P_hi"]), net.flow(inputs["P_lo"])
    return {"ratio": q_hi / q_lo, "perfusion": q_hi / Qc}
