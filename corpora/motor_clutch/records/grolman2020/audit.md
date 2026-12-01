# Audit: grolman2020

Second reading of the record against the page images (pp. 2-9, 18, 24-27). Figures were not re-read
(that is the next job).

## Values checked, no change
- `stress_low_text`, `stress_high_text` (p. 2): "2 Pa to 40 Pa" matches the page image.
- `stress_fig2e` (p. 3): "10 Pa" matches the Fig. 2E caption.
- `collagen_plasticity` (p. 4): "0.16 to 0.4" matches; ref. 23 is Nam et al. 2016 (p. 9), so `from_source: nam2016` is right.
- `fig4a_plasticity` (p. 5): the image labels read "Plasticity: 0.27 / 0.17 / 0.12" under Non-binding / Dynamic / Covalent; the table maps them correctly to positions 3 / 2 / 0.
- `E_low_text`, `E_mid_text`, `E_high_text` (p. 3), `E_*_fig4g` (p. 5, caption 1.1, 3.4, 8), `E_mid_fig4g_panel` (p. 5, panel titles 1.1 / 3.6 / 8.0 kPa), `E_mid_fig4a` (p. 5), `E_mid_figS21` (p. 26): all match.
- `indent_side` (p. 8, "5 × 5"), `indent_count_si` (p. 18, "25"): match.

## Models checked, no change
- `kmc_plastic_clutch` (p. 6 Fig. 5A; p. 26 SI Fig. S22): the Norton-Hoff law and each S22 line match the page image as printed, including `10^-10`, `Frecord*dt/t` and the `(Fmean>Ftalin)` reinforcement form. The diagram (ka in series with the dashpot eta parallel to the slider sigma_y, all in parallel with kl) matches the record. `runnable: false` is a judgement of the first reader; no parameter value is printed anywhere in the article or SI, which I confirm.
- `gel_plasticity_at_stress`, `indent_array`, `curve_at`, `curve_peak`: processing models; their order (covalent, dynamic-bis, dynamic, non-binding) matches the Fig. 5 caption (p. 6).

## Printed model results
- The only result the paper claims from its model is the Fig. 5B KMC curve (p. 6), plus the words about it (pp. 4, 7). Both are already compared through the figure readings. No printed result is left uncompared. The qualitative claim "For materials with lower plasticity, the spreading speed reaches an asymptote" (p. 4) is not compared; it has no number.

## Unstated inputs
- `added.yaml` is empty, which is consistent: no model is run with assumed inputs.

## Questions added
- `q_plasticity_definition_discussion` (p. 7): the Discussion also calls the metric "the ratio of irreversible to reversible deformation", adding to `q_plasticity_definition`.
- `q_dynamic_bis_modulus` (p. 3): disagreement with `q_dynamic_bis`, which says the dynamic-bis gel has no stated modulus; Fig. 2A has a "Dynamic bis-10kDa" bar. Also notes that the Fig. 2A rheology moduli (about 4 kPa) are above the 3.6 kPa of the text.
- `q_norton_hoff_units` (pp. 6, 27): (sigma/eta)^N is a strain rate only for N = 1 if eta is a viscosity, as S22 calls it.

## Changes to existing entries
- None: no transcription errors were found.
