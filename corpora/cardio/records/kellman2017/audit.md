# Audit of kellman2017 (second reading, 2026-12-03)

I checked every datum in `data.yaml` against the page images of PDF pp. 1, 4, 5, 6, 7, 8, 9, 10, 12 and 13:
digits, signs, units and pages. **No transcription error was found.** I also checked the models against
the text. The tissue models (Eqs. 1-2, p. 7) are not run, which is the first reader's documented choice. The
timing, window, T2* and extraction models are from words or reconstructed. `t2star_correction` keeps the
printed form in `equation`, and `q_t2star_ratio_form` already records the problem with it.

## Corrections
- `slices_ts160` (p. 5/6): the note said the Fig. 3 caption prints "TS 95 and 160 ms". The caption actually
  prints "T2 = 95 and 160 ms"; it is the legend that says TS. I corrected the note and added question
  `q_fig3_caption_t2`.

## Added data (printed but not recorded)
- `disc_fermi_stress`, `disc_fermi_rest` and `disc_btex_rest` (p. 13): the Discussion's 3.4/0.95 and 1.03.
  Added consistency comparisons `cmp_disc_fermi_stress`, `cmp_disc_fermi_rest` and `cmp_disc_btex_rest` against the Results (p. 10).
- `abs_peak_aif_stress_sd`, `abs_peak_aif_rest_sd`, `abs_peak_myo_stress_sd`, `abs_btex_rest_sd`,
  `abs_fermi_stress_sd` and `abs_fermi_rest_sd` (p. 1): the abstract's SDs. Each has a `cmp_abs_*_sd` comparison against p. 10.
- `abs_t2s_peak` (p. 1): T2* "approximately 10 ms". Added `cmp_abs_t2s` against `t2s_stress_mean` (approximate, so it gets no verdict).
- `aif_ti` (p. 4, Table 1, TI 23.8 ms) and `myo_ts_flash` (p. 5, Table 2, TS 100 ms). The paper does not
  say how these are composed, so they are not compared. See `q_ts_composition`.
- `b1_nominal` (p. 3, "approx. 27 μT"), `b1_range_lo`/`b1_range_hi` (p. 7, 17.5 and 29.6 μT) and
  `fa_pct_lo`/`fa_pct_hi` (p. 7, 65 and 110%). New quantities: `b1_amplitude` and `relative_flip_angle`.

## Added models, runs, comparisons
- Model `b1_relative_fa` (reconstructed: FA ∝ B1), runs `run_fa_rel_lo` and `run_fa_rel_hi`, comparisons
  `cmp_fa_rel_lo` and `cmp_fa_rel_hi` (p. 7 against p. 3). Both ends imply a nominal amplitude of 26.9 μT.

## Added questions
- `q_ts_composition` (unstated_model, p. 4): how TI and TS follow from TD, the preparation and the k-space centre.
- `q_fig3_caption_t2` (possible_error, p. 6): the long TS is printed as "TI = 160" (p. 5) and "T2 = 95 and 160 ms" (Fig. 3 caption).
- `q_b1_nominal_approx` (choice, p. 3): the B1 check rests on the approximate 27 μT.
- `q_abstract_phantom_5pct` (reading, pp. 1, 9): "within 5%" holds only for the T2*-corrected AIF fits
  (0.90 and 0.94 without correction).

## Checked and left as the first reader had them (no disagreement)
- `added.yaml`: every item has a basis and alternatives. `hct_added` lists 0.40 and 0; `pf_aif_added` lists 0.75. The slice
  durations are built from Table 2 and covered by `q_slice_durations_added`.
- The p. 4 "TE2 = 1.76 μs" against Table 1's 1.76 ms is recorded as printed in both places (`q_te2_unit`).
- The abstract's SNR of 17.7 ± 6.6 differs from the Results' 21.8 ± 7.6; this is verified on the page images (`q_snr_abstract`).
- The blood volume printed in "(ml/g)" as 13.0 and 9.2 is verified on p. 10 (`q_vb_unit`). The Fig. 12 caption's "mmol/min/g" is verified on p. 12 (`q_fig12_unit`).
- The p. 12 "de Bazelaire [15]" citation is verified (`q_ref_debazelaire`).

## Not added
- Approximate statements without a model: "approximately 10% greater [Gd]" and "overestimated by 10%" (p. 10),
  "approx. 40% higher CNR" (Fig. 3), "<15% error in flow" (p. 12), and the residual magnetization bounds (p. 7).
  Figures are left to the next job.

Validator: `kellman2017: SOUND (0 errors, 7 warnings)`. The warnings are the stress/rest and raw/LUT run inputs, which differ by design.
