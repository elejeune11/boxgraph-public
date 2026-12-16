# Figures of hutchinson2013

All readings use the record's own code at 1200 dpi: `figures/_fig.py` (calibration and curve
tracing), panel specs in `figures/_panels.py`, and `figures/_marks.py` for the two double-line
marks of Fig. 8. The axes are blue (left and bottom only) and the curves black. Ticks are found
from the image and matched to the printed labels, a straight line (in log10 for a log axis) is
fitted through them, and the largest misfit is added to every interval. Curves are traced
column by column from a seed (a choice of curve, not a value). Leader lines are blue and so are
not in the curve mask; labels and formulas inside the plots are blanked.

Every reading was checked with `boxgraph figure check`, and the overlay was inspected (in the
second pass for all readings, including those of the first pass, whose overlays could not be
drawn then). Every magenta mark sits on the curve named in `what`.

## Panels

- **Fig. 2, left (p. 5)**: read. `fig2_C111`, `fig2_C112`, `fig2_C122` (top, middle, bottom
  curves, as labelled), at r = 0.55, 0.75, 1.25, 1.5, 1.75, 1.95. Linear axes, 3 x ticks + the
  axis origin at 0.5, 4 y ticks + origin at -1.0; misfit 2.3 px. Compared with
  substrate_coefficients_A3 (`run_coefficients_fig2`). The figure repeats Table 1, which is
  compared digit by digit; the reading adds the values between the table rows and at r = 0.55 and
  0.75, below 1.0, where the model departs from Table 1 (q_table1_small_r).
- **Fig. 2, right (p. 5)**: read. `fig2_C222`, `fig2_C212`, `fig2_C211` (top, middle, bottom).
  Misfit 2.6 px. C211 leaves the plot through the bottom axis near r = 1.8, so it is read only to
  1.75 (own run `run_coefficients_fig2_C211`).
- **Fig. 3 (p. 7)**: read (first pass). `fig3_K_free` (T1 = 0), `fig3_K_bonded` (U1 = 0); misfit
  2.6 px. The T1 = 0 curve is seeded on each side of the crossing at r = 1.
- **Fig. 4 (p. 7)**: read. `fig4_r025`, `fig4_r050`, `fig4_r100`, `fig4_r150`, `fig4_r200`, the
  normalized traction against U2(0)/l for case 1, at |U2(0)/l| = 0.06-0.09 where the five lines
  separate (values where a line has already left the plot are not asked for). Misfit 2.7 px. Each
  curve is seeded on both sides of the origin (the trace never passes through the crossing at 0),
  by the value nearest a stated number: markers drawn along the lines add short runs of ink below
  them, so the lines cannot be counted from the bottom. The two labels name r = 0.25 ... 2.00
  without saying which line is which; the order (lowest line r = 0.25, top line r = 2.00, middle
  straight line r = 1.00) follows the caption, with upward deflection taken as U2(0) > 0; see
  question q_fig4_order. Compared with the new model traction_relation_eq2_17 (Eq. 2.17 solved for
  the traction, printed K) and its variant traction_relation_signfix.
- **Fig. 5(a) (p. 10)**: partly read. `fig5a_r05`, the r0S = 1/2 curve, at 1/mu_R = 30, 100, 300,
  600, where it runs clear above the other three. Log axes; the y axis has only two labelled ticks
  (0.01, 0.10) so its misfit cannot be measured (x misfit 0.4 px). Compared with
  bilayer_postbifurcation_A10 (eps_C). The r0S = 1, 3/2 and 2 curves lie within about a line width
  of each other over the whole range, and at the left end (1/mu_R < 10) all four cross and touch:
  left out as indistinguishable.
- **Fig. 5(b) (p. 10)**: read (first pass). `fig5b_r05`, `fig5b_r1`, `fig5b_r15`, `fig5b_r2`; misfit
  0.7 px. For r0S = 2 only 1/mu_R <= 100 is read: beyond that the line touches the r0S = 3/2 line.
- **Fig. 6 (p. 10)**: read (first pass). `fig6_r05` ... `fig6_r2`; misfit 3.0 px.
- **Fig. 7(a) (p. 11)**: left out. A sketch of eps/eps_C = 1 + b xi^2 for chosen b: no model
  output and no values.
- **Fig. 7(b) (p. 11)**: read (first pass). `fig7b_boundary`, the b = 0 boundary; misfit 2.3 px.
- **Fig. 8 (p. 12)**: read. `fig8_r0S`, `fig8_rF`, `fig8_rS` at 1/mu_R = 2.0, 2.5, 3.0, 3.6, 4.0
  (the crossing of the r0S and (r_F)_C lines near 3.3 is avoided); misfit 3.0 px. The three
  readings agree with each other through (r_S)_C = r0S (r_F)_C (Eq. 4.2) to within their intervals.
  Compared with the new model boundary_at_modulus, which solves b = 0 for r0S at given 1/mu_R
  (about 100 s per point). Also read: the two horizontal marks, `fig8_biot_mark` and
  `fig8_crease_mark`, each drawn as a pair of thin lines; the value is the pair's midpoint and the
  interval spans both lines. See question q_fig8_marks.
- **Fig. 9 (p. 12)**: read (first pass). `fig9_r05` ... `fig9_r2`; misfit 2.6 px. Near
  1/mu_R = 1000 the top two curves come within a line width: those readings are flagged ambiguous
  and their interval spans both.
- **Fig. 10 (p. 13)**: left out. An illustration of the wrinkle shape for chosen u2^(2) = +-0.2,
  not a result.

Curve order in Figs. 5(b), 6 and 9 (which line is which r0S) follows the order of the labels and
leader lines, and is confirmed by the monotone ordering of the model outputs: l_F/h rises with r0S,
while b and u2^(2) fall with r0S.

## What the readings settle

Second pass:

- Fig. 2: all six C_abg curves are reproduced by substrate_coefficients_A3 at every point read
  (0.55 <= r <= 1.95). The figure's range starts at r = 0.5, so it cannot settle q_table1_small_r,
  whose large departures are at r = 0.2 and 0.4.
- Fig. 4: reproduced at every point by traction_relation_signfix (K of the opposite sign) and not
  by the printed K, except the straight r = 1.00 line, which both reproduce. This supports
  q_K_sign, but the order of the lines comes from the caption (q_fig4_order).
- Fig. 5(a): the r0S = 1/2 curve is reproduced by the bilayer analysis at all four points.
- Fig. 8: (r_F)_C is reproduced; r0S along the boundary is close (1-2% low) and (r_S)_C is not
  reproduced, the same shift as q_boundary_173 (q_fig8_boundary_offset). The readings answer the
  audit question q_fig8_not_compared: on the boundary (r_F)_C stays below r_crease while (r_S)_C
  lies above it, as the text says. The Biot and creasing marks are drawn 1-2% below the printed
  r_Biot = 3.383 and r_crease = 2.38 (q_fig8_marks).

First pass (unchanged): K of Fig. 3 for T1 = 0 matches the sign-reversed K; the U1 = 0 curve
matches substrate_K_case2_D11 (q_K_case2). Fig. 5(b) is reproduced; Fig. 6 by the halved b
(q_b_factor); Fig. 7(b) by the zero of b; Fig. 9 is not reproduced by the printed u2^(2)
(q_u2_fig9).
