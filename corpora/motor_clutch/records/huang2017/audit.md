# Audit of huang2017

A second, independent reading against the page images (2026-11-28). The figure readings were not
checked; the next job does that.

## Checked, no change needed

- Table 1, T12 vinculin and Vt (`t12_*`, `vt_*`, p. 5): all 24 values match the page image: digits, signs,
  the `5.5 x 10^-3` exponent, and the (-)/(+) columns. The CIs in the notes match too.
- Table S1 (`ss_*`, p. 37): all 12 values match, including `1.5E-2` written as `1.5 x 10^-2`.
- Low-force lifetimes and counts (`t12_lowforce_*`, `vt_lowforce_*`, p. 24), Fig. 1C means and n
  (p. 3), Fig. 2 and Fig. S3 counts (pp. 3, 26), Fig. S10/S11 counts (pp. 34-35), stiffnesses and the
  10% force change (p. 13), Table S4 and the simulation settings (pp. 22, 40), abstract results (p. 2),
  90% weak occupancy (p. 4): all match.
- `catch_bond_two_state` (p. 4): rate law kij(F) = k0ij e^{|F| xij/kBT} matches the printed equation and
  SI Eq. 27 (p. 22). The mean-absorption-time solution in model.py is correct for the two bound states.
- `force_change_on_unbinding` (pp. 12-13): SI Eqs. 2-4 and kxb = 2kV / kV are as printed.
- `weak_fraction` (p. 22): S1/S2 = k21/k12, as printed.
- No transcription errors found. Nothing in the first reading was changed.

## Added

- `s2_*` (12 data, Table S2, p. 38) and `s3_*` (12 data, Table S3, p. 39): the ranges of the
  polarity-resampled refits. Each Table 1 parameter is compared with its range (`cmp_s2_*`, `cmp_s3_*`,
  purpose consistency).
- Model `series_stiffness` (Table S4, p. 40, from words: "a series stiffness") with inputs
  `s4_clutch_stiffness` (5 pN/nm), `s4_substrate_lo` (0.01), `s4_substrate_hi` (100), runs
  `run_kappa_lo` / `run_kappa_hi`, and comparisons `cmp_kappa_lo` / `cmp_kappa_hi` against the printed
  range ends `s4_kappa_lo_printed` (0.01) and `s4_kappa_hi_printed` (4.8).
- Quantities `molecular_clutch_stiffness`, `substrate_stiffness`, `filament_stiffness`.
- `actin_stiffness_ref47` (~8 pN/nm for a 5 um filament, p. 13, from ref. 47): an input to kcon.
- `t12_inferred_filaments` (28) and `vt_inferred_filaments` (19) (Fig. S3E-F caption, p. 26).
- `t12_tau_intermediate_text` (~10 s at 7 to 10 pN, measured, p. 3).

## New questions

- `q_missed_event_rate` (unstated_model, p. 12): the missed-step error rates (<5% at 2-20 pN, 5-10%
  below 2 pN) are said to come from a Poisson process with k10, but T12's k10 is load-independent
  (x10 = 0 both ways), so the stated model cannot give load-dependent rates; not compared.
- `q_kappa_equals_kV` (reading, p. 40 and p. 13): κ = 0.25 pN/nm equals the measured kV, though Table S4
  justifies it as a clutch-substrate series stiffness.
- `q_figS3_panel_letters` (possible_error, p. 26): the Fig. S3 caption labels the E-F results "(C)" and
  "(D)"; the counts 28 + 10 = 38 and 19 + 10 = 29 agree with panels C-D.

## Disagreements with the first reader

- None that change a value or model. The first reader's choices (kBT = 4.11 pN nm with alternatives,
  initial occupancy from SI p. 17, reading of "12 s" and "10 times") are judgement calls with
  questions already open (`q_kT`, `q_initial_state`, `q_tau_peak_reading`, `q_ratio_reading`). I would
  have made the same choices.

## Validator

`boxgraph validate`: SOUND, one warning that cannot be cleared: `actin_orientation_sim` is stochastic but
not runnable, so it has no refinement.
