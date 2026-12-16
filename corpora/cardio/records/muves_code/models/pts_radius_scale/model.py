# Port of the radius written to the CFD input file, muVES_3D.m line 866:
#   fprintf(FID,'%f\n', r(i)/max([w,h,l])/mean(pxdens(1)/pxdens(2))*downfactor);
# where r = branchdata.Rad, already scaled to um by line 786 (Rad*pxdens(1)*downfactor), and the coordinates
# of the same file (lines 846-853) are voxel indices of the downsampled volume divided by max([w,h,l]).
# Checked on the released pair Test Images/test3D_radius.pts and test3D.mat (software: true only to reach
# them): implied_df = mean(written radii) * max([w,h,l]) / mean(Rad), which line 866 makes equal to
# downfactor * pxdens(2)/pxdens(1). r_pts_over_coords is how many times larger the written radius is than the
# same radius in the file's own coordinate unit (voxel / max([w,h,l])): pxdens(1) * downfactor^2 as coded.
import os


def run(inputs, settings):
    with open(os.path.join(os.environ["BOXGRAPH_SOURCE"], settings["file"])) as f:
        vals = [float(t) for t in f.read().split() if t[0].isdigit() or t[0] in "-."]
    mean_pts = sum(vals) / len(vals)
    implied = mean_pts * inputs["maxdim"] / inputs["mrad"]
    # the radius in the coordinates' unit would be Rad / (pxdens(1) * downfactor) / max([w,h,l])
    true_pts = inputs["mrad"] / (inputs["px"] * inputs["df"]) / inputs["maxdim"]
    return {"implied_df": implied, "r_pts_over_coords": mean_pts / true_pts, "n": float(len(vals))}
