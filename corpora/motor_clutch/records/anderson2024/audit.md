# Audit of anderson2024 (second reading, 2026-12-01)

Every value in `data.yaml` that has a printed value was checked against the page images (pp. 4, 6, 7, 8,
10, 12). Figure readings were not checked here; the next job checks them.

## Values checked, no change
- `t1_*` (Table 1, p. 4): 50, 50, 2 pN, 120 nm/sec, 1 1/sec, 1 pN/nm, 2 pN. All match the image; ks, cs and koff* are printed "Variable".
- `t2_*` (Table 2, p. 8): Atot printed 10 with superscript 5 (the text layer reads "105"), so `"10^5"` is right; 200, 1, 0.001, 5000, 100, 1000, 10, 0.1, 2, 120, 1, 0.1, 0.8, 2 match.
- `ks_*`, `cs_*`, `koff_*` (Fig. 2B-D legends, p. 7): match the legends; the boxed entries are ks = 0.005, cs = 40, koff = 0.01, as recorded.
- `cs_text_lo`, `cs_text_hi`, `L_conversion`, `eta_model_lo`, `eta_model_hi`, `eta_budday` (p. 6): 10-60 "pN/nm", 20 um, 0.5 to 15 kPa*sec, 3 to 15 kPa*sec match. The unit question (`q_cs_unit`) is right.
- `v_def_mean`, `v_def_sem`, `v_def_mean_pm_sem`, `n_def_obs`, `n_def_cells_pdx`, `n_def_cells_u251` (pp. 5-6): 2.2, 0.52, n = 22, 14 and 8 match.
- `cms_n_cells`, `cms_duration` (p. 4): 10 cells, 6 hours match.
- Fold changes and percentages (pp. 8, 10, 11, 12): "over 4-fold", 65%, 63%, 3.5-fold, 1.5-fold, 4-fold and 1.5-fold, 1.5-fold, 10-fold, 2.3-fold match.

## Models checked, no change
- `viscosity_from_damping` (p. 6): eta = cs/L; units checked by hand (10 pN*s/nm over 20 um = 0.5 kPa*s).
- `mc_kelvin_voigt`, `mc_kv_spring_load` (pp. 4-6, Fig. 2A, Table 1): no equation is printed; both are translations from words of the same description and take the Table 1 symbols and units as printed. Which reading to run is the first reader's judgement; not changed.
- `line_speed`, `histogram_stats`: processing of plotted lines and bins, signs consistent with the figures (pulling negative).

## Added
- `v_def_range` (p. 6, Fig. 1J caption): new datum, the printed range of pulling speeds "0–7 nm/sec".
- `cmp_max_line_speed`: new consistency comparison. The run `run_max_line_speed` (the 'Max Exp Stretch' line of Fig. 2B) produced `max_line_speed` but nothing compared it; it is now compared with the upper end of the printed range.
- `q_cms_table_ref` (p. 4, reading): the Methods say the simulator's parameters are in Table 1; they are in Table 2.
- `q_kv_target_range` (p. 6, overstated_claim): the text says the parameters were chosen to give deformations of 20–40 um at about 1 nm/sec; most plotted curves reach about 10–28 um at 150 min.
- `q_run_note_ref` (runs.yaml, reading): the notes of the Fig. 2B-D runs point to a question `q_kv_numerics` that does not exist; the content is in `q_kv_unstated` and `q_sl_numerics`. The run notes were left as written.

## Unstated inputs
- `t_window` (added.yaml) has a basis and alternatives (60, 100 min). The unprinted time step, the number of averaged simulations and the defaults of the parameters a panel does not vary are recorded as questions (`q_kv_unstated`, `q_sl_numerics`, `q_kv_defaults`). No disagreement.

## Disagreements
- None with the first reader's judgements. The remaining validator warnings (the CMS is not run or refined, so Fig. 2E-F are not compared) follow from the first reader's decision `q_cms_not_runnable`, which the audit leaves as it is.

Validator: SOUND (0 errors, 3 warnings).
