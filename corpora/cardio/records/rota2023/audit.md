# Audit of rota2023

Second, independent reading against the page images of pp. 2, 4, 5, 7, 8, 9, 10, 14 and the text of p. 15.

## Changes

- `time_reduction_printed` (p. 4): the page image prints "(−91.3%)"; the record had "91.3" (the text layer drops
  the minus). Corrected to `printed: "-91.3"` with a note. The paper prints every time reduction as a signed
  relative change (also "−46.12%", "−78.47%" on p. 5).
- `time_reduction` model (p. 4) and the `time_reduction` quantity description: changed to follow the corrected
  datum, `(t_reduced - t_full) / t_full` in percent (signed relative change) instead of
  `(t_full - t_reduced) / t_full`. Only the sign convention changed, to match what is printed.
- `source.yaml` notes: point (3) updated to the signed value.
- New question `q_time_reduction_rounding` (p. 4): the printed times give −91.35%, which rounds to −91.4%, not
  the printed −91.3%; within the rounding of 1.17 min.

## Checked and found as printed

- Bland-Altman values (p. 2): 1.94, 0.88, 0.2107, 3.6688 um; 0.33, 1.43, −2.5, 3.1 mm (minus on −2.5 confirmed
  on the image).
- Bland-Altman values (p. 5): 3.39, 3.64, −10.5, 3.8 um; 5.7, 12.7, −30.5, 19.1 um (both minus signs confirmed;
  biases printed without sign, as recorded in `q_badl_bias_sign`).
- Times 13.53 and 1.17 min (p. 4).
- Network values (p. 7): 100/200/400 Pa; medians 126.4, 303.1, 545.5 um/s; means 155, 354, 596 um/s; computed
  171.3, 342.6, 685.2 um/s; WSS 1.7, 3.5, 7.0 x 10^-2 Pa (negative exponents confirmed on the image).
- dv and dWSS equations and values (p. 8): `dv = Δp/(8 μ l) 2 r dr ≈ 107 μm/s`, `dWSS = Δp/(2 l) dr ≈ 14 mPa`,
  dr ≈ 1.6 um; the models `dv_uncertainty`, `dwss_uncertainty` match the printed forms.
- Poiseuille system, `R_i = 128 μ L_i/(π D_i^4)`, `τ_i = 4 μ v_i / r_i` (p. 10): `poiseuille_vessel` and
  `poiseuille_network` match.
- Fig. S2 caption (p. 14): 15 um, 1.6 um, 100 um, 500 um/s, avg 133 mPa, SD 14 mPa; "106" scenarios appears
  on the image without a superscript, and `q_n_scenarios` already records reading it as 10^6.
- Added inputs `mu_medium_added` and `loa_multiplier_added` have a basis and real alternatives.

## Validator warnings left as they are

The nine "never compared" warnings (`ba2d_*_bias/sd`, `badl_*_bias/sd`, `wssmed_comp_100`) are on values used
as run inputs: the Bland-Altman bias and SD (pp. 2, 5) feed the limit-of-agreement runs, and the 100 Pa WSS median
(p. 7) is the reference of the linearity runs. No model in the paper produces them from printed inputs.

## Disagreements

None with the first reader's judgements. The eight-vessel network results of Fig. S2(d, e) (pp. 14-15) print no
numbers and are only plotted; they are left for the figure job.
