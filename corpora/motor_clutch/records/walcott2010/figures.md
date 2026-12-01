# Figures of walcott2010

Every reading is done by the record's own code (`figures/<id>.py`), which calibrates the axes from the tick marks
and labels it finds in the rendered crop and reports its misfit; each was checked with `boxgraph figure check` and
its overlay looked at (`figwork/<id>.png`, not committed). All plotted values are simulation or model outputs
(origin `predicted`, `fitted` for the drawn ζ0): the paper reports no measurements.

## Read

- **Fig. 3D (bottom)**, p. 4, steady-state n_sf^inf against N, four turnover series (1500 dpi). Circle markers
  found by a fixed-radius Hough vote on each series' fill (white, light gray 184, mid gray 119, black), so partly
  covered markers are centred on their own outline; x from the y axis and the N = 5 tick, y from the axis and the
  0.5 tick, checked on the "20" and "1.0" labels (misfit 3.5 px, about 0.002 in n). Readings
  `fig3d_bottom_k0` (N = 6-30; N = 2-5 hidden under the 0.003 markers), `fig3d_bottom_k0003` (N = 2-15, 20, 25, 30),
  `fig3d_bottom_k003` (N = 3-15, 20; N = 2 hidden), `fig3d_bottom_kinf` (N = 2-8; the rest hidden under the 0.03
  markers on the axis). The solid line through the 0.003 points is read where it is clear of markers
  (`fig3d_bottom_fitline_k0003`, N = 8.5-10.5 and 15.5-17.5). Compared with the SI's fit (fit_quality, with the
  legend's and the main text's turnover values) and the drawn fit line with the printed constants (reproduction).
- **Fig. 3D (top)**, p. 4, n_sf against t/τ for N = 7: the thin horizontal n_sf^inf lines for k_to τ = 0
  (`fig3d_top_ninf_k0`) and 0.003 (`fig3d_top_ninf_k0003`), read left of the markers (t/τ = 20-100); y from the axis
  and the 0.5 tick, checked on the "1.0" label (misfit 2.5 px); x from the "300" label (the ticks are under
  markers; the lines are horizontal). Compared with the N = 7 points of the bottom panel (consistency). The third
  line (k_to τ = 0.03, near 0.06) runs under markers and the fitted curve everywhere and was not read.
- **Fig. 4 (main)**, p. 6, n_sf^inf against E (kPa) for N = 10, 20, 30, 50 (1100 dpi): `fig4_N10`, `fig4_N20`,
  `fig4_N30` at E = 1-9.5 kPa, `fig4_N50` at E = 2-9.5 kPa (below 2 kPa it lies on the axis). Axes fitted on all
  visible ticks (every 1 kPa, every 0.1), misfit 0.6 px. The curve is the k-th dark run from the top in the column.
  Below 1 kPa (the gray band) the curves are too steep and close to separate. No comparison: the coupled model's
  parameters are not given (q_fig4_parameters).
- **Fig. 4 (inset)**, p. 6, simulation points with ±sd against E (Pa) (1500 dpi): `fig4_inset_N10` (points on the
  upper curve) and `fig4_inset_N20` (lower curve); discs found by morphological opening, error-bar ends followed
  up/down the stem to the cap (the lower end at E ≈ 160 Pa for N = 20 is hidden and mirrored); axes from ticks
  every 100 Pa and 0.5, misfit 0.2 px. The two discs near E = 0 belong to both curves. No comparison (unstated
  parameters).
- **Fig. S2A**, p. 15, nondimensional force against V up to 120 (1500 dpi): the dot band (`figS2a_dots`, V = 10-115);
  x ticks every 20, y from the axis and the labelled 5 tick; misfit 0.2 px. Its peak (V ≈ 41) is compared with the
  text's "up to almost V = 40" (no verdict: approximate).
- **Fig. S2B**, p. 15, the same for V ≤ 5: the Eq. S2 line (`figS2b_line`) and the dot band (`figS2b_dots`) at
  V = 0.6-4.6, off the tick marks; ticks every 0.5 and 5, misfit 3.5 px. Eq. S2 entered as F ∝ V with an unknown
  prefactor: it reproduces the drawn line (slope 4.93) and does not follow the dots (approximation), see
  q_figS2_linear_claim.
- **Fig. S5B**, p. 17, sliding rate (L/τ) against t/τ (1000 dpi): the dashed line, right of the traces
  (`figS5b_dashed`, 0.0587), and the four overlapping turnover traces as a band (`figS5b_band`: median crossing,
  interval from the lowest to the highest trace). x ticks every 150, y from the axis and the 0.1 tick. Both
  averaged in time and compared with the caption's "constant at 0.06".

## Left out

- **Fig. 1, Fig. 2, Fig. 3A, Fig. S1, Fig. S3 (top), Fig. S5A**: drawings and schematics, no values.
- **Fig. 3B, Fig. S4B-C, Movie S1**: simulation snapshots, no values.
- **Fig. 3C (left)**: n_sf against t/τ for τ = 1 and τ = 1/3: about a hundred white and gray markers overlap so
  that most are partly or wholly covered; the series cannot be assigned point by point, and the drawn line is
  mostly hidden. **Fig. 3C (inset)**: no y-axis labels (ticks only), so it cannot be calibrated.
  **Fig. 3C (right)**: five series (N = 7-30) in five close gray levels piled on one curve; indistinguishable.
- **Fig. 3D (top) markers and fitted curves**: three series overlapping on two near-identical rising curves; only
  the horizontal n_sf^inf lines were read (above).
- **Fig. S2B inset**: a zoom of the shaded box without axis labels of its own.
- **Fig. S3 (bottom)**: b/b0Lin and bAng/h² against α; the axes carry only symbolic marks (h/L, L/h, π/2) and the
  curves are schematic.
- **Fig. S4A** and its inset: nine series (three boundary conditions × three bundle sizes) drawn with three marker
  sizes in three grays, heavily overlapping; indistinguishable.

## What the figures settle

See q_figures_read_2026: the stress-fiber fit matches the points it was fitted to and the drawn fit line; the
legend's turnover values (0.003, 0.03) fit the points at least as well as the main text's, bearing on
q_turnover_values; ζ0 = 0.06 is consistent with Fig. S5B; the N = 7 steady states agree between the two panels of
Fig. 3D. Fig. S2B bears against the caption's claim that Eq. S2 is "reasonably good" for V ≤ 1 (q_figS2_linear_claim).
