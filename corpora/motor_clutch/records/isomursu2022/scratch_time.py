import sys
import time

sys.path.insert(0, "corpora/motor_clutch/records/isomursu2022/models/module_pool_ssa")
import model  # noqa: E402

base = dict(nm_max=1000, nc_max=750, n_mod=10, Nc=7500, Fm=2, vm=120, kon=1, koff=0.1, Fb=2, kc=8)
st = dict(koff_cap=100, t_total=float(sys.argv[1]), t_skip=20.0, seed=1)
for Nm in (10000, 4000):
    for ks in (0.3, 1, 3, 10, 30, 100):
        t0 = time.time()
        out = model.run({**base, "Nm": Nm, "ks": ks}, st)
        print(Nm, ks, round(out["F_trac"], 1), round(out["v_flow"], 2), round(time.time() - t0, 2), flush=True)
