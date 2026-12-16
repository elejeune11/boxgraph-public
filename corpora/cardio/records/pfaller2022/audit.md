# Audit of pfaller2022

This is a second reading against the page images (pp. 3-6, 9-10, 13, 15) and the text of every page. No figures were read in this audit.

## Checked, no change
- Every value in `data.yaml` matches its page image: digits, sign and unit. These are `Kt_eq14` (p. 5), `Kt_eq17` (p. 6), `E_deformable`, `h_over_r_deformable` and `Ehr_printed` (p. 13), `n_models`, `centerline_mean`, `centerline_total` and `runtime_ratio_text` (p. 10), all 16 Table 1 error entries and both runtimes with their standard deviations in notes (p. 10), and `dp_coarct_3d`, `dp_coarct_1d` and `dp_coarct_0d` (p. 13). The PDF has a text layer, so the numbers carry no OCR exponent errors.
- `stenosis_N_eq14` (p. 5): the equation and code match Eq. 14 as printed. That includes the leading minus, the unsquared (S0/Ss - 1), Kv = 32 (L/D0)(S0/Ss)^2 and Kt = 1.52.
- `poiseuille_N_eq10` (p. 5) matches Eq. 10. `stenosis_dp_0d` (p. 6) matches Eqs. 15-17 as printed: R = 8 mu l/(pi r^4) and R_expansion = Kt rho/(2 S0^2)(S0/Ss - 1)^2 |Q|.
- `stenosis_N_eq14_corrected` and `stenosis_dp_1d_corrected` are kept as variants beside the printed model. Each correction states its evidence.
- I checked by hand that the printed Kv/Re term reduced over a uniform segment gives 32 mu L r^2 Q/(D0^2 S0). That equals the 0D Poiseuille resistance at the stenosis radius, so the mapping in `rel_dp_1d_same_as_0d` is consistent.
- `added.yaml` is absent, which is correct: every input of a run is printed. The only unstated choice is the definition of Re, which is in `q_eq14_re`.
- The ROM-to-3D coarctation comparisons (`cmp_coarct_1d_vs_3d`, `cmp_coarct_0d_vs_3d`) are labelled as model-to-model verification, not validation. That is correct.

## Changes
- Added datum `runtime_ratio_discussion` (p. 15, "roughly three-fold computational costs") and comparison `cmp_runtime_ratio_discussion` against `runtime_ratio_pred`. This printed claim was not yet compared. It is approximate, so it gets no verdict.
- Added question `q_rigid_k1` (pp. 5, 9, unexplained_difference). For rigid-wall 1D runs, p. 5 sets k1 = 0 and k3 to a large value, but p. 9 uses k1 = k3 = 1000 kPa.
- Added question `q_model_0075_label` (pp. 13, 15, possible_error). The text calls model 0075_1001 a normal aorta, but the Fig. 8 caption calls it tricuspid atresia.

## Disagreements with the first reader
- None that change a verdict. One small observation: `stenosis_dp_0d` takes the element radius at the stenosis area Ss. Section 2.4.4 (p. 9) says a 0D element uses the radius averaged between both branch ends. In the uniform-segment reduction both readings give the same radius, so I added no question.
