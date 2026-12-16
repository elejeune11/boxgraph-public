# Audit of hoshi1990

A second reading of the paper (PDF pp. 1-7) against the record. Page images were read for every
value and for the kinetic scheme. Figures were not re-read; that is the next job.

## Values checked, no change

- `open_dur_control_text` "0.8" and `open_dur_trypsin_text` "2.2" ms (p. 1): match the page.
- `open_dur_control_fig1c` "0.9" and `open_dur_trypsin_fig1c` "2.2" ms (p. 2, Fig. 1C labels): match.
- `ddG_inactivated_printed` "≈ 3" kcal/mol ("approximately 3") and `ddG_transition_printed` "1.5" kcal/mol (p. 2): match, with ref. 2 cited after them.
- `temperature_printed` "19 to 21" degC (p. 6, ref. 7): match.
- Figure data (`tail_*_fig1c`, `kappa_fig4b`, `gamma_fig4b`, `lambda_fig4b`): citations and panel names checked against pp. 2 and 4. Figure readings were not re-checked.

## Models checked, no change

- `coi_rate_estimators` (p. 4, Fig. 4B legend): the four estimators match the legend as printed, including the legend's "C <- I" label for the fourth (already `q_fig4b_c_from_i`). kappa = [nb x to]^-1 also matches the Fig. 3C legend (p. 3).
- `coi_open_duration`: 1/(gamma + kappa) and (gamma + kappa)/kappa follow from the scheme on p. 2. This model is built from words.
- `coi_free_energy`: built from words. The paper does not state the method (already `q_energy_method`).
- `tail_mean`: area under a survival curve. This model is built from words and fits the Fig. 1C legend's definition of the tail distribution.

## Disagreements and additions (open questions only; nothing in the record changed)

- New question `q_gamma_direction` (p. 2): the printed scheme puts gamma above the right-pointing arrow (C -> O), but the record uses gamma as the closing rate, which follows the text's "into and out of the closed state (gamma and delta)". The labels are ambiguous in the paper. The numbers are unaffected because the model uses the C <- O panel.
- New question `q_open_dur_text_conditions` (p. 1, p. 2 legend): the record gives the text's 0.8 and 2.2 ms the condition +20 mV, but they may be the box-plot medians pooled over -20 to +50 mV. The first reader's condition is kept.
- New question `q_burst_criterion` (p. 3, Fig. 2 legend): the burst criterion "1.0 or 1.2 ms" and the 1-2 kHz filtering affect every rate estimator.
- New question `q_fig2_holding_voltage` (p. 3): the Fig. 2 legend prints the holding voltage as "≤70 mV" without a minus sign. No value in the record depends on it.
- Added inputs: `temperature_added` (293 K, alternatives 292 and 294 K) has a basis and real alternatives. No disagreement.
- Uncompared printed results: none found. The paper's other model-derived numbers (kappa in Fig. 3C, the rates for the point mutants in Fig. 6) are only plotted, and the figure job reads them. The burst statistics that `coi_rate_estimators` needs are printed only in the 3-D plot of Fig. 2C (already `q_rate_estimators_inputs`).
