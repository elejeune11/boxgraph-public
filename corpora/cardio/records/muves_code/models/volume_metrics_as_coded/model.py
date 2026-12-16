# Port of muVES_3D.m's network-level volume metrics, run on the released result Test Images/test3D.mat (its
# segmented, aligned volume mvn.bw, read with scipy; software: true only to reach the file):
#   line 791      realAlat = nnz(bwmorph3(bw,'remove'))
#   lines 805-812 PCR: eigenvalues of the covariance of the white voxels' coordinates, largest first, cumsum/sum
#   line 897      volFrac = nnz(bw)/numel(bw)
#   line 899      realAlat = realAlat*pxdens(1)^2*downfactor^2
#   line 900      S_over_V = realAlat/(numel(bw)*pxdens(1)^3*downfactor^3)
# bwmorph3(bw,'remove') sets a voxel to 0 when all six face neighbours are 1 (outside the volume counts as 0):
# what is left is bw minus its 6-connected erosion with a zero border. MATLAB's order of operations is kept.
# s_over_v_extravascular is ours: the same surface over the volume that is not vessel, as the paper words S/V
# ('the ratio between the vascular surface ... and the extra-vascular volume', p. 4).
import os

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import binary_erosion, generate_binary_structure


def run(inputs, settings):
    m = loadmat(os.path.join(os.environ["BOXGRAPH_SOURCE"], settings["file"]), squeeze_me=True,
                struct_as_record=False)["mvn"]
    bw = np.asarray(m.bw).astype(bool)
    px, df = inputs["px"], inputs["df"]
    inner = binary_erosion(bw, structure=generate_binary_structure(3, 1), border_value=0)
    count = int((bw & ~inner).sum())
    real_alat = count * px ** 2 * df ** 2
    n, nw = bw.size, int(bw.sum())
    sv = real_alat / (n * px ** 3 * df ** 3)
    sv_extra = real_alat / ((n - nw) * px ** 3 * df ** 3)
    c = np.argwhere(bw).astype(float)
    c -= c.mean(axis=0)
    ev = np.sort(np.linalg.eigvalsh(np.cov(c.T)))[::-1]
    pcr = np.cumsum(ev) / ev.sum()
    return {"vol_frac": nw / n, "real_alat": real_alat, "s_over_v": sv, "s_over_v_extravascular": sv_extra,
            "pcr1": float(pcr[0]), "pcr2": float(pcr[1])}
