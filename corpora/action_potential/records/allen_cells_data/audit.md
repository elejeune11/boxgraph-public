# Audit of allen_cells_data

## 2026-12-23

A targeted job: every Long Square, Ramp, Noise 1 and Noise 2 sweep of the ten cells. The `.pkl` files were not
opened. Nothing was deleted, no id changed, and no earlier value, model or run was edited. No sample of a
recording is in the record.

### 1. Version

- `source.yaml` `version` equals the output of `boxgraph digest` (`sha256:f883ffd1...86761b`).

### 2. Values checked

- Every datum that cites a file (182 single values, old and new, and 110 tables with 982 values) was compared by
  script with the line it names: no difference. No transcription error was found in the earlier data.

### 3. Data added (`<id>` = each of the ten specimens)

- From `full_sweeps/specimen_<id>_sweeps.json`; the line of every value is in the datum's note, by sweep:
  - `ls_amp_table_<id>`, `ramp_amp_table_<id>`, `noise1_amp_table_<id>`, `noise2_amp_table_<id>`:
    `stimulus_absolute_amplitude` by sweep (origin reported; unit as in `q_table_units`).
  - `ls_nspk_table_<id>`, `ramp_nspk_table_<id>`, `noise1_nspk_table_<id>`, `noise2_nspk_table_<id>`:
    `num_spikes` by sweep (origin measured). Null counts are left out, not entered as 0 (`q_null_counts`).
  - `ls_fi_table_<id>`: the same Long Square counts against the step amplitude, one point per sweep.
  - `ls_vpeak_table_<id>`: `peak_deflection`; `ls_prevm_table_<id>`: `pre_vm_mv`.
- From `full_sweeps/specimen_<id>_metadata.json` (origin measured): `ef_adaptation_<id>` line 16,
  `ef_avg_rate_<id>` 17, `ef_avg_isi_<id>` 18, `ef_slope_<id>` 19, `ef_peak_t_ramp_<id>` 21, `ef_ri_<id>` 22,
  `ef_tau_<id>` 23, `ef_threshold_<id>` 24, `ef_vrest_<id>` 26.
- Conditions: the tables carry the protocol, the onset and duration of the stimulus and the cell; the metadata
  features the cell and, where the key or teeter2018 (p. 14) gives it, the protocol. All carry `specimen`.

### 4. Models, runs and comparisons added

- `long_square_features`, `ramp_features`, `noise_features` (our own, role processing): they read the files
  through `allen_sweep_features`' parser (`built_from`) and use the shared `spikes.py`. `sustained` was moved
  from `spikes.py` to `excitability.py`, word for word, by someone else during this job; the model imports it from there. Spike times are found from the samples that
  decide them; on five sweeps (569469018: 30, 47; 518290966: 4, 61, 69) they were compared with the shared
  `spike_times` on the whole trace and are identical.
- Definitions follow teeter2018 p. 14 (input resistance, time constant, rest, threshold current, f-I slope, latency) and SI
  Eq. 40 (agreement of repeats). They were written before these runs were made and none was changed afterwards;
  the notes of an earlier analysis of the same files (not published),
  whose other definitions of resistance and time constant differed from the metadata, had been read by then.
- Runs `run_ls_<id>`, `run_ramp_<id>`, `run_noise1_<id>`, `run_noise2_<id>` (forty; about 4 s for the four runs
  of a cell, with their checks).
- Comparisons (170), as evaluated with the project's builder on this date:
  - reproduced in all ten cells: `cmp_ls_amp_*`, `cmp_ls_nspk_*`, `cmp_ls_fi_*`, `cmp_ramp_amp_*`,
    `cmp_ramp_nspk_*`, `cmp_noise1_amp_*`, `cmp_noise1_nspk_*`, `cmp_noise2_amp_*`, `cmp_noise2_nspk_*`,
    `cmp_ef_peak_t_ramp_*`; and `cmp_ef_threshold_*` in nine;
  - not reproduced at the stored digits only: `cmp_ls_vpeak_*`, `cmp_ef_vrest_*`,
    `cmp_ef_threshold_534524026` (`q_stored_digits`), and `cmp_ef_tau_*` in nine cells (`q_ef_tau`);
  - not reproduced (one f-I slope, 526950199, close) by a real difference: `cmp_ef_ri_*` (`q_ef_input_resistance`), `cmp_ef_slope_*`
    (`q_ef_fi_slope`), `cmp_ef_tau_509881736` (`q_ef_tau`), `cmp_ls_prevm_*` (`q_pre_vm_window`).
- `ef_avg_isi_*`, `ef_avg_rate_*`, `ef_adaptation_*` are not compared: their sweep is not named
  (`q_ef_sweep_not_named`).

### 5. Quantities

- 23 quantities added, each with `canonical` or the reason for `canonical_none`. Mapped: `peak_step_potential`
  (membrane_potential), `resting_potential`, `rheobase` (rheobase_current), `fi_curve_slope`
  (frequency_current_slope), `mean_firing_rate`, `first_interval_rate`, `steady_firing_rate` (firing_frequency),
  `input_resistance`, `input_resistance_steady` (input_resistance), `membrane_time_constant`. The registry has no
  entry for a spike latency, an interspike interval, an adaptation index, the onset of sustained firing, a ramp
  threshold or the agreement of repeats; it was not changed.
- `references.yaml`: `ref-teeter2018` added.

### 6. Disagreements and open points (nothing changed)

- `q_origin_of_new_values`: the new counts are `measured`, the first reader's `nspk_table_*` stay `reported`.
- `q_testable_models`: the models of other records these data could test, and what each would need. It also says
  which reasons of the earlier `q_no_crossval_*` questions no longer hold.
- `q_noise_levels` (possible_error, about teeter2018 p. 10), `q_ramp_zero_filling`,
  `q_ramp_and_step_threshold`, `q_repeat_agreement`, `q_sweeps_audit_bookkeeping`.

### 7. Validation

- `boxgraph validate corpora/action_potential/records/allen_cells_data`: SOUND, 0 errors, 1 warning (byte sizes
  of the HDF5 parser of `allen_sweep_features`, taken for printed values: `q_sweeps_audit_bookkeeping`).

## 2026-12-22

A second, independent reading of `corpus/action_potential/code/allen_cells_data` against the record. No
earlier `audit.md` existed. The `.pkl` files were not opened. Nothing was deleted and no id changed.

### 1. Version

- `source.yaml` `version` equals the output of `boxgraph digest` on the folder
  (`sha256:f883ffd1...86761b`): the code present is the code that was read.

### 2. Values checked against their citations (no transcription error found)

- `t_offset_script`, `duration_script`: `goncalves_sweeps/extract_AllenDB_python2.py` lines 22 and 23, as
  written (`815.`, `1450.`).
- `specimen_*`, `sweep_*` (ten cells): the pairs are on the lines cited (line 6: 509881736,39; line 7:
  566517779,46, 567399060,38, 569469018,44, 532571720,42; line 8: 555060623,34, 534524026,29,
  532355382,33; line 9: 526950199,37 and 518290966,57).
- `nspk_table_*`, `amp_table_*`, `start_table_*`, `dur_table_*` (ten cells): each read again from
  `full_sweeps/specimen_<id>_sweeps.json` in the row of the recorded sweep; digits and line numbers agree
  (518290966: lines 558, 567, 573, 569; 509881736: 2334, 2343, 2349, 2345; 566517779: 486, 495, 501, 497;
  567399060: 438, 447, 453, 449; 569469018: 318, 327, 333, 329; 532571720: 270, 279, 285, 281; 555060623:
  918, 927, 933, 929; 534524026: 1086, 1095, 1101, 1097; 532355382: 1398, 1407, 1413, 1409; 526950199: 78,
  87, 93, 89).
- `dendrite_*` (ten cells): `full_sweeps/specimen_<id>_metadata.json` line 56, `"spiny"` in all ten.
- `spiny_paper`, `spikes_paper`, `sweep_paper_*`: against goncalves2020 `text/page-023.txt` lines 53-57;
  as printed.
- Statements of the questions checked against the source: the 28 pairs of the script (lines 6-10) and the
  spike counts `q_script_list` quotes (532571720 sweeps 38, 47, 49: 3, 1, 2; 567399060 sweep 44: 4;
  555060623 sweep 33: 9); the window values in `goncalves_code/utils.py` lines 93-94 (`q_extraction_window`);
  the script's `t_on` = 205.0 ms and `t_off` = 1204.98 ms (`q_duration_one_sample`, script lines 52-53).
  All hold.

### 3. Changes

- `duration_script`: note added saying where its unit (ms) comes from (the code's own use, script lines 43
  and 46); the value is unchanged.
- `amp_table_*` (ten data): note added that the unit pA is not the file's: the same row says
  `"stimulus_units": "Amps"` (518290966: `specimen_518290966_sweeps.json` line 574; the other cells: lines
  2350, 502, 454, 334, 286, 934, 1102, 1414, 94). New question `q_table_units` (possible_error).
- `start_table_*`, `dur_table_*` (twenty data): note added that the file gives no unit for these fields
  (seconds, by the NWB trace).
- New data `prevm_table_*` (ten): the sweep table's `pre_vm_mv` of the recorded sweep
  (`specimen_<id>_sweeps.json` lines 563, 2339, 491, 443, 323, 275, 923, 1091, 1403, 83), under the new
  quantity `pre_stimulus_potential`.
- New data `nsweeps_manifest_*` (ten): `num_sweeps` of `full_sweeps/manifest_summary.json` (lines 7, 14,
  21, 28, 35, 42, 49, 56, 63, 70), under the new quantity `sweep_count`.
- New model `sweep_table_count` (our own code, role processing), runs `run_nsweeps_*` and reproduction
  comparisons `cmp_nsweeps_*` (ten): the length of each sweep table against the manifest's `num_sweeps`.
  Run directly, the model gives 91, 127, 69, 93, 50, 61, 62, 51, 90, 58: equal to the manifest in all ten.
- New data `recordings_paper_wahl2026` (printed "10", wahl2026 p. 27, App. F.4.1; `from_datum:
  hh_recordings`) and `recordings_paper_goncalves2020` (printed "8"; the paper prints the word "eight",
  pp. 11 and 23; that record holds no datum for it), under the new quantity `recording_count`.
- New model `folder_cell_count` (our own code, role processing; counts the manifest's specimens whose
  files are present, and the pickles by file name only), run `run_folder_cells`, and consistency
  comparisons `cmp_cells_wahl2026`, `cmp_pickled_wahl2026`, `cmp_cells_goncalves2020`. Run directly, the
  model gives 10 and 10: wahl2026's 10, not goncalves2020's eight. The miss is the finding the first
  reader already describes; the comparison names it (`explained_by: q_cell_count`).
- New questions: `q_table_units` (possible_error), `q_origin_of_table_values` (reading),
  `q_conditions_not_in_folder` (unstated_input), `q_audit_bookkeeping` (bookkeeping).
- `source.yaml` `notes`: a paragraph on the audit appended; the first reader's text is unchanged.

### 4. Model against the code it adapts

- `allen_sweep_features` is the first reader's own reader, not a port of the script
  (`q_own_reader`). Its `stated` lines (script lines 39-45) hold what it cites; its unit factors agree with
  the script's (A to pA and V to mV against the script's `i *= 1e6` to uA, line 44, and `v *= 1e3`, line 45).
  It differs from the script by design, as its notes say: it measures on the whole sweep, not on the
  815 ms / 1450 ms window (script lines 46-47). Nothing changed. `model.py` was not edited, so its cached
  runs stand.
- The validator's remaining warning (model.py "holds 18 ... 20") concerns byte offsets of that model's
  HDF5 parser, not the spike counts 18 and 20; left as it is (`q_audit_bookkeeping`).

### 5. Links to the papers' records

- `recordings_paper_wahl2026` is linked to `wahl2026/hh_recordings` (`from_datum`), the datum wahl2026's
  record holds for the 10 recordings.
- goncalves2020's record holds no datum for the eight (cell, sweep) pairs, "spiny" or "at least 10 spikes"
  (they are in its notes and questions), so `spiny_paper`, `spikes_paper`, `sweep_paper_*` and
  `recordings_paper_goncalves2020` stay linked by `from_source` only, as the first reader left them.
- No other value in the folder is printed in either paper (window, step amplitudes, onset, sampling rate:
  `q_extraction_window`, `q_protocol_claim`).

### 6. Disagreement (nothing changed)

- `nspk_table_*`: entered with origin `reported`; the second reader would enter the Allen pipeline's spike
  counts as `measured` (this source is the recordings and the measurements on them). Left as the first
  reader's judgement; question `q_origin_of_table_values` (reading), citing
  `specimen_518290966_sweeps.json` line 558.

## Repairs for cross-record comparison

- **Registry mapping** (`quantities.yaml`; no quantity was left with neither `canonical` nor
  `canonical_none`):
  - `stimulus_amplitude`: `canonical: injected_current`, `convention: {sign: 1, reference: absolute}`. The
    sign is not stated in words in the folder; it rests on the key `stimulus_absolute_amplitude`
    (`specimen_518290966_sweeps.json` line 567) and on the NWB stimulus trace being positive during the
    step. Said in the convention's note.
  - `pre_stimulus_potential` (new): `canonical: membrane_potential`, `convention: {sign: 1, reference:
    absolute}`; not mapped to `resting_potential`, because the same row gives a holding current (`leak_pa`)
    and the metadata hold a separate `ef__vrest`.
  - `spike_count`: was already `canonical: spike_count`; unchanged.
  - `canonical_none`, each with its reason: `allen_specimen_id`, `sweep_number` (identifiers);
    `spike_count_class` (one paper's selection criterion, not an excitability class); `dendrite_type`
    (morphology); `stimulus_start_time` (an onset within a record, not the index of a time course, so not
    the registry's `time`); `stimulus_duration`; `extraction_window_offset`,
    `extraction_window_duration`; `sweep_count`, `recording_count` (new, counts).
- **Conditions on the datum**:
  - `nspk_table_*` (ten): the step that the count was taken at is now in `conditions`, as printed in the
    same row: `stimulus_amplitude` (mapped to `injected_current`), `stimulus_start_time`,
    `stimulus_duration`, and `sweep_number` (lines as in section 2).
  - `amp_table_*`, `start_table_*`, `dur_table_*`, `prevm_table_*`: `sweep_number` added as a condition.
  - Not added, because the source does not hold them: temperature, solutions (in no JSON file, nor the
    script; not printed by goncalves2020 pp. 11, 23 or wahl2026 p. 27). Question
    `q_conditions_not_in_folder`.
- **Specimens and kinds of value**: every datum of one cell (`specimen_*`, `sweep_*`, `nspk_table_*`,
  `amp_table_*`, `start_table_*`, `dur_table_*`, `prevm_table_*`, `nsweeps_manifest_*`, `dendrite_*`,
  `sweep_paper_*`) now carries `specimen: "<Allen specimen id>"`, the label the script (lines 6-10), the
  file names and goncalves2020 (p. 23; Fig. 4f, p. 10: "ID 518290966") use. `nspk_table_*` and
  `prevm_table_*` carry `stat: single`. No other record carries a specimen label for these cells, so there
  is no match to report for `corpora/action_potential/specimens.yaml`.
- **Model inputs**: no model of this record holds a temperature or another registry condition as a fixed
  number, and none has two inputs of one canonical quantity; nothing to change.
- **Roles**: all three models reduce or count released data and are `role: processing`
  (`allen_sweep_features` already was).
- **Class labels**: the record's two category quantities (`spike_count_class`, `dendrite_type`) are not
  classes of excitability; not mapped to `excitability_class`.
- **goncalves2020, "8 or 10 cells"** (the point for that record, seen from this one): the folder's count is
  now a run (`run_folder_cells`) compared with both papers' printed numbers (`cmp_cells_wahl2026`,
  `cmp_cells_goncalves2020`); goncalves2020 p. 23 and wahl2026 p. 27.
- The other points of the repair list name other records and were not acted on here.

## Validation

- `boxgraph validate corpora/action_potential/records/allen_cells_data`: SOUND, 0 errors, 1 warning (the
  HDF5 offsets, above). The verdicts of the new comparisons were not read from a build; the two new models
  were run directly and their outputs are given in section 3.
