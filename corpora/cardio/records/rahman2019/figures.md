# Figures of rahman2019

All readings are in code (`figures/`), rendered at 1200 dpi. The plots are embedded bitmaps
upscaled about six times, so edges come in blocks of about 6 px; marker and bar edges are found by
colour. Every reading was checked with `boxgraph figure check` and its overlay looked at.

- **Fig. 1 (p. 3)**: left out. It is a flow chart of screening and test completion. Its Venn counts
  are recorded as printed data (`venn_*`), not as a figure reading.
- **Fig. 2 (p. 4)**: left out. It is a photograph of the catheter laboratory.
- **Fig. 3 (p. 6)**: left out. It shows two single-patient example traces (pressure, velocity, wave
  intensity), not group data.
- **Fig. 4A (p. 7)**: read as `fig4a_pe_normal` and `fig4a_pe_mvd`. Each value is the top of the
  solid (accelerating) part of a stacked bar at Rest, Hyperemia and Exercise. The hatched part is 100
  minus it. No error bars are drawn.
- **Fig. 4B (p. 7)**: read as `fig4b_normal` and `fig4b_mvd`. These are the BEW and BCW bar heights
  at peak exercise. No error bars are drawn.
- **Fig. 5, MR panel (p. 8)**: read as `fig5_mr_normal`, `fig5_mr_functional` and
  `fig5_mr_structural`, with the shared method in `_fig5.py` (axis ticks found and fitted, marker
  found by colour at each category). Normal CFR at 1 min is left out: the blue square lies under the
  red circle.
- **Fig. 5, Heart Rate panel (p. 8)**:
  - normal CFR (`fig5_hr_normal`) and structural MVD (`fig5_hr_structural`) use the `_fig5.py`
    method. Normal CFR at 50% Peak is left out because it lies under the red circle.
  - functional MVD (`fig5_hr_functional`, added in this pass) is read at Peak and Hyperaemia only,
    using the triangle-base method below. At Rest, 1 min and 50% Peak the triangle is under the blue
    and red markers.
- **Fig. 5, Systolic BP panel (p. 8)**:
  - normal CFR (`fig5_sbp_normal`), functional MVD (`fig5_sbp_functional`, at 1 min, 50% Peak and
    Hyperaemia) and structural MVD (`fig5_sbp_structural`) use the `_fig5.py` method.
  - the functional point at Peak, which the earlier pass left out, is now read as
    `fig5_sbp_functional_peak` with the triangle-base method. It gives 161.0 [159.9, 162.0] mmHg, with
    the error cap at 167.1. The text prints 161 (`cmp_f5_sbp_peak_functional`). The triangle is mostly
    under the blue error cap, and its base shows.
- **Fig. 5, RPP panel (p. 8)**:
  - normal CFR (`fig5_rpp_normal`) and structural MVD (`fig5_rpp_structural`) use the `_fig5.py`
    method.
  - functional MVD (`fig5_rpp_functional`, added in this pass) is read at Rest, 50% Peak and Peak
    with the triangle-base method. At 1 min and Hyperaemia the triangle is under the blue square. The
    Peak value is compared with the printed 19 519 (`cmp_f5_rpp_peak_functional`).
- **Fig. 6 (p. 9)**: left out. It is a schematic summary.

**Calibration and misfit.** Both methods find the y-axis ticks and fit them to the printed labels
with a straight line. The largest misfit, in pixels with a floor of 0.5 px, is added to every
interval. The x categories are the five ticks below the axis.

**Triangle-base method** (`_fig5_tri.py`). In this method:
- Where another series is drawn over an orange triangle, the general method can take an error-bar cap
  or a sliver of the triangle for the marker. The earlier pass therefore left these points out.
- The flat base of a triangle sets it apart from a cap: the base has orange to both sides of the
  category column, narrows upward, and has no stem and no other marker directly below it.
- The marker centre is half a marker height above the base. The height is taken as the base width
  (a clean triangle in the MR panel is as tall as wide), and it is measured in each panel.
- The interval adds a sixth of the height, which covers the difference between the bounding-box
  centre and the centroid.
- The error cap is the thin, near-symmetric run above the apex. It is joined to the apex by a stem
  that may be hidden under another series.
- A triangle with no clean base is returned with no value, and it is not in `at`.

**Error bars.** Fig. 5 error bars are drawn upward only, and the caption does not say what they are
(`unstated`). The lower end is taken as the mirror of the upper. Where no cap is seen, the bar is
reported as at most the marker's half height.

**Use of the readings.** The figure readings are compared with the text's means as consistency
checks. They also give the endotype MR values at exercise, which the text does not print, and the
RPP = HR x SBP check. The plotted structural resting MR (about 6.3) bears on `q_structural_rest_mr`,
as the record's notes say. No open question is settled by the readings added in this pass. The
functional HR and SBP are still missing at Rest, so RPP = HR x SBP cannot be formed for the
functional group.
