# Port of the 'REAVER-like' network mean radius as muVES computes it: muVES_2D.m lines 681-683 and muVES_3D.m
# lines 891-893:
#   bwd = bwdist(~bw); bwdsk = bwd; bwdsk(<skeleton mask>==0) = 0; mRad_REAVER = mean(bwdsk(bwdsk>0)) * pxdens(1)
# where the skeleton mask is imrotate(sk,90) in 2D (sk = bwskel(bw)', line 191) and sk itself in 3D (sk was
# permuted [2 1 3] after Skeleton3D, line 410). Run on the released results in Test Images/*.mat (the segmented
# bw and the skeleton the script saved), read with scipy; software: true only to reach those files.
# bwdist(~bw) is the Euclidean distance from each voxel to the nearest background voxel (scipy's
# distance_transform_edt of bw). imrotate(A, 90) turns A 90 degrees counterclockwise, as numpy's rot90(A, 1).
# Not ported: the script's sk at that point is rebuilt from the branches kept after pruning (2D lines 447-450,
# 3D lines 674-679); the .mat holds the skeleton before pruning (2D line 196, 3D line 412), which is used here.
import os

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import distance_transform_edt


def mask_as_coded(sk):
    return np.rot90(sk, 1) if sk.ndim == 2 else sk


def radius(path, px, mask_fn):
    m = loadmat(os.path.join(os.environ["BOXGRAPH_SOURCE"], path), squeeze_me=True, struct_as_record=False)["mvn"]
    bw = np.asarray(m.bw).astype(bool)
    sk = np.asarray(m.skel.sk).astype(bool)
    mask = mask_fn(sk)
    if mask.shape != bw.shape:
        raise ValueError(f"skeleton mask {mask.shape} does not match bw {bw.shape}")
    d = distance_transform_edt(bw)
    v = d[mask]
    v = v[v > 0]
    return float(v.mean()) * px, float(v.size), float(mask.sum())


def run(inputs, settings):
    r, n_in, n_sk = radius(settings["file"], inputs["px"], mask_as_coded)
    return {"r_dt": r, "n_inside": n_in, "n_skeleton": n_sk}
