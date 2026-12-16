# Audit of fitzhugh1961

Second reading of the record against the page images. Figures were not read (next job).

## Checked, no change

- `a_fig1`, `b_fig1`, `c_fig1`, `z_fig1` (p. 4, Fig. 1 caption): a = 0.7, b = 0.8, c = 3, z = 0 match the page.
- `x1_fig1`, `y1_fig1` (p. 3): x = 1.20, y = -0.625 match, minus sign included.
- `rheobase_fig3` (p. 9): -0.124 and -0.128 match the text and Fig. 3 labels.
- `a_fig2`, `b_fig2`, `c_fig2`, `z_fig2_train` (p. 7): Fig. 2 labels match; z = -0.4 has its minus sign on the image.
- `I_fig12_5` to `I_fig12_400` (p. 18): step labels -5, -10, -50, -100, -200, -400 uA/cm2 match.
- `hn_line_085`, `hn_within_01` (p. 12): "within 0.1 by the line h + n = 0.85" matches.
- Models `bvp_step_trace`, `bvp_rheobase`, `bvp_singular_point` (pp. 3, 5): Eqs. 1, 2, 4, 5 are coded as printed (also as printed in the Fig. 2 inset, p. 7).
- Model `hh_step_trace`: HH 1952 rate functions, conductances and reversal potentials (HH sign convention) are coded correctly; the code uses I = C dV/dt + I_ion.
- Eq. 6, M, its characteristic polynomial and conditions 7-10 (p. 6) were rechecked by hand; they agree. Fig. 3 caption (P' stable for z = -0.128) and Fig. 5 (P' an unstable focus for z = -0.4) agree with conditions 7-8 at the singular points (x1 about 1.12 and 0.90). These are qualitative, with no number to compare.
- The (z, x) characteristic of the complete system, z = (x - a)/b - x + x^3/3 (p. 16), follows from Eqs. 4, 5.
- `q_xclamp_y` (p. 17): the printed y(t) of the x-clamp solution was confirmed on the image to lack the y1 exp(-bt/c) term.

## Changes

- `hh_step_trace/model.yaml` (`equation`, p. 17): the description read "-I = C dV/dt + ...", but the code (correctly, for the HH 1952 convention used in Fig. 12) integrates I = C dV/dt + I_ion with cathodal I negative. Changed the string to "I = C dV/dt + ...". The paper does not print the HH equations; the code was not changed.
- Added `rheobase_hh_fig8` (p. 14, Fig. 8): the step labels -2.2, -2.3 (no impulse) and -2.35, -2.4 (impulse) uA/cm2 place the HH rheobase between -2.3 and -2.35. This printed result was not compared. Added the quantity `hh_rheobase`, the model `hh_rheobase` (built from `hh_step_trace`, `from_words`), the run `run_hh_rheobase` (at the existing added `T_hh_added`), the comparison `cmp_hh_rheobase` and the refinement `ref_hh_rheobase_step`. The HH equations at 6.3 degC give about -2.24 uA/cm2, which is not reproduced. Recorded in `q_hh_rheobase`, with the label reading in `q_fig8_labels`.
- Added `T_fig6_right` (p. 13, Fig. 6 right): the label "6.3 degC" on the reduced (V, m) HH phase plane, the only temperature printed in the paper.

## Disagreements (recorded as questions, first reader's choices left as they were)

- `q_hh_temperature_printed` (p. 13): `T_hh_added` and `q_hh_unstated` say the paper does not state the HH temperature. Fig. 6 (right) prints 6.3 degC for the reduced system. The added value is the same and stays as an added input for Figs. 6 left and 7-12. Its basis could cite the label.

## Not added

- Fig. 4 (z = +0.4 pulse, p. 10) and Fig. 9 (I = +5 uA/cm2 pulse, p. 15): anodal break excitation, pulse duration not printed, qualitative.
- Fig. 10 (I = -10 uA/cm2 limit cycle, p. 15): the same step is already compared through Fig. 12.
- Fig. 11 axis unit "ma/cm2" for the HH I-V (p. 16): a figure item, left to the figure job.
