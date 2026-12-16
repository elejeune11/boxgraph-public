# Variant of reaver_radius_as_coded with the skeleton mask laid on the segmented image it was computed from:
# 2D: bwskel(bw) (the saved sk is bwskel(bw)', muVES_2D.m line 191, so its transpose); 3D: the saved sk permuted
# back [2 1 3] (muVES_3D.m line 410 permuted Skeleton3D's output). Everything else as the script (muVES_2D.m
# lines 681-683, muVES_3D.m lines 891-893), including the missing downsampling factor in the scaling.
import os

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import distance_transform_edt


def run(inputs, settings):
    m = loadmat(os.path.join(os.environ["BOXGRAPH_SOURCE"], settings["file"]), squeeze_me=True,
                struct_as_record=False)["mvn"]
    bw = np.asarray(m.bw).astype(bool)
    sk = np.asarray(m.skel.sk).astype(bool)
    mask = sk.T if sk.ndim == 2 else np.transpose(sk, (1, 0, 2))
    if mask.shape != bw.shape:
        raise ValueError(f"skeleton mask {mask.shape} does not match bw {bw.shape}")
    d = distance_transform_edt(bw)
    v = d[mask]
    v = v[v > 0]
    return {"r_dt": float(v.mean()) * inputs["px"], "n_inside": float(v.size), "n_skeleton": float(mask.sum())}
