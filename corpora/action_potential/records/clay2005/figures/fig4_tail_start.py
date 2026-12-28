"""Fig. 4, top panel (p. 8): the first current of each tail at the holding potential, -90 mV, as a fraction of the current at the end of the step to 50 mV, against the potential of the step before it; outward positive"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib2", Path(__file__).with_name("_lib2.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)
L = H.L


def read(image, at):
    m = L.ink(image)
    k = 3970 / 2559
    base = float(np.median([H.run_at(m, c, 953 * k, 12, 60)[0] for c in range(60, 350, 10)]))
    line = np.nonzero(m[int(945 * k):int(962 * k), :int(262 * k)].sum(axis=0) >= 8)[0]
    gaps = [(a[1], b[0]) for a, b in zip(L.runs(line), L.runs(line)[1:])]
    on = max(gaps, key=lambda q: q[1] - q[0])          # the break of the line at the start of the step
    on = 0.5 * (on[0] + on[1])
    G = {50: [(320, 915), (340, 890), (360, 830), (380, 760), (400, 690), (420, 610), (440, 545), (460, 490), (480, 435), (500, 385), (540, 300), (600, 220), (680, 155), (760, 113), (853, 84)],
         30: [(340, 928), (370, 897), (400, 835), (430, 770), (470, 690), (520, 600), (560, 530), (620, 455), (700, 390), (780, 340), (858, 310)],
         10: [(370, 940), (420, 910), (470, 860), (520, 800), (580, 730), (640, 675), (700, 630), (780, 583), (858, 544)],
         -10: [(400, 946), (460, 933), (520, 912), (580, 885), (640, 855), (720, 815), (790, 783), (860, 757)]}
    def end(v):
        g = H.guide(G[v], k)
        c = max(c for c in range(int(845 * k), int(870 * k)) if H.run_at(m, c, g(c), 14 * k, 60))
        q = [H.run_at(m, c - i, g(c - i), 14 * k, 60) for i in range(3, 12)]
        return c, float(np.median([w[0] for w in q if w]))

    T = {50: [(875, 1128), (1000, 1093), (1200, 1050), (1400, 1017), (1600, 996), (1800, 982), (2000, 972)],
         30: [(875, 1047), (1000, 1030), (1200, 1002), (1400, 985), (1600, 972)],
         10: [(875, 973), (1000, 966), (1200, 962)], -10: [(875, 930), (1000, 935), (1200, 940)]}
    _, r50 = end(50)
    yf = H.scale_from(base, r50, 0.0, 1.0, mis=3)

    res = []
    for v in at:
        g = H.guide(T[int(v)], k)
        q = [H.run_at(m, c, g(c), 14, 40) for c in range(int(877 * k), int(886 * k))]
        q = [w for w in q if w]
        res.append(L.point(881 * k, float(np.median([w[0] for w in q])), None, yf, 6, x_as=v))
    return res
