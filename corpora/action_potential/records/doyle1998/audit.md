# Audit of doyle1998

Second reading, against the page images of PDF pages 1-9 (page 10 is the publisher's cover sheet).
The PDF has a digital text layer, so the extracted text matched the images everywhere it was checked.

## Checked, no change
- All 27 data in `data.yaml` checked against the page images (pp. 1, 2, 3, 4, 5, 6, 7): digits, signs,
  powers of ten (`selectivity_margin` "10^4" and `throughput_max` "10^8", p. 1, are superscripts on
  the image), units and pages all match. `cavity_diameter_p2` and `helix_end_distance_p5` are printed
  with "~" (OCR ";").
- `filter_voltage_fraction` (p. 6) and `mean_ion_spacing` (p. 7): both are arguments the paper makes
  in words; the models match the text as printed. No printed equation is in the paper.
- `cmp_spacing_4M`: (4 M x N_A)^(-1/3) = 7.46 A against the printed 7.5 A; `cmp_filter_voltage`:
  100 - 20 = 80. Both reproduce.
- No printed result from a model is left uncompared. The only other numbers (Table 1 statistics, the
  4.0/5.0 A difference-map resolutions, the 2.5/3.5 A Bragg spacings, the Fig. 5 GRASP settings, the
  crystallization recipe) feed no model; the first reader left them out on purpose (source notes).
- `added.yaml` is empty, which is right: neither model needs an input the paper leaves out. The
  spacing convention is a choice, already recorded as `q_spacing_convention`.

## Changes
- Added question `q_ion_separation_conditions` (kind `reading`, pp. 3, 4, 7, note 24 p. 9): the 7.5 A
  separation comes from Rb+/Cs+ difference maps, but p. 7 places it "In about 150 mM K+", which is the
  condition `ion_separation_p7` carries and the 4 M KCl comparison rests on.

## Disagreements
- None with the first reader's judgements. Recording "about 20%" (`tea_electrical_distance`) and
  "about 7.5 Å" as plain values, so they get a verdict, is the first reader's choice and is left as it is.

## Re-read with the revised guide

Third reading (2026-12-21), text of pp. 1-9 against the record, page images of pp. 1, 6 and 7 opened.

### Audit
- All 27 data of `data.yaml` checked again (pp. 1-7): digits, signs, powers of ten ("10^4", "10^8"
  are superscripts on the p. 1 image), units, pages and quotes match. No transcription error; no
  value changed.
- `filter_voltage_fraction` (p. 6) and `mean_ion_spacing` (p. 7) match the words as printed; code unchanged.
- Added a printed result not compared before, the "twelve in total" aromatic residues of the cuff
  (p. 7): data `tyr_count_p7` ("four Tyr side chains", p. 7), `trp_per_subunit_fig8c` ("two Trp
  residues (W67, W68)", Fig. 8C caption, p. 8) and `aromatic_count_p7` ("twelve", p. 7); quantities
  `residue_count_per_channel` and `residue_count_per_subunit`; model `aromatic_cuff_count`
  (from words, N = N_Tyr + n N_Trp); run `run_aromatic_cuff`; comparison `cmp_aromatic_cuff`
  (consistency); question `q_aromatic_cuff_count` (choice: the sum is not printed).
- Added question `q_cterm_residues_removed` (possible_error, pp. 1 and 9): "residues 126 to 158"
  removed (33 residues) against "Thirty-five carboxyl terminal amino acids were cleaved" (note 24).
- Checked and left out, as the first reader did: the text's "93 %" and "67%" completeness (p. 1)
  against Table 1's 93.3% and 66.6% (p. 4), and R-free 29.0% / R-cryst 28.0% (p. 2) against
  Table 1; they agree and feed no model.
- `added.yaml` stays empty: the new model needs no unstated input.

### New fields
- `canonical_none` given on all 21 quantities of `quantities.yaml` (the validator warned that none was
  mapped). None is a registry quantity; `k_concentration` (pp. 7, 9) is the K+ of a crystal solution
  or of bulk KCl, not the registry's concentration outside or inside a cell.
- `stat`, `n`, `spread`: the paper gives nothing. No value is printed as a mean with a spread, a
  number of crystals or trials, or a range; "about" and "~" stay in the notes and printed strings.
- `specimen`: the paper gives nothing. No value is tied to a labelled crystal; the native data are
  merged from six sets of several L90C crystals (Table 1 caption, p. 4), and the Rb+ and Cs+ soaks
  (note 24, p. 9) carry no label.
- `convention`: none declared. The paper prints no membrane, reversal, holding or step potential and
  no signed current or flux. `electrical_distance` and `physical_distance_fraction` (p. 6) are
  counted from the cytoplasm; their descriptions now say so, with the paper's words. Recorded as
  `q_no_conventions_declared` (bookkeeping).
- Printed constants in `model.py`: the validator gives no such warning. The 100 of
  `filter_voltage_fraction` (the whole voltage, in percent) and Avogadro's number and the unit
  factors of `mean_ion_spacing` are not printed in the paper. No code changed.
- `scheme`: the paper gives nothing; no model is a set of states with rates.
- `referent` added on input `delta` of `filter_voltage_fraction` (p. 6): the paper says what it
  stands for (the voltage TEA traverses from the cytoplasm to its site at the top of the cavity,
  measured in ref. 15). No `range`: the paper gives no bounds for it, nor for the 4 M of
  `mean_ion_spacing` (p. 7), which is the authors' comparison value and gets no referent.

### Disagreements
- None with the earlier readers' judgements.

## Fourth reading (2026-12-22)

An independent reading of the text of pp. 1-9 against the record; page images of pp. 1, 3 and 5
opened (the PDF has a digital text layer, and the images agree with it wherever a value is recorded).

### Audit
- All 30 data of `data.yaml` checked (pp. 1-8): digits, signs, powers of ten, units, pages and quotes
  match. On the images: "10^4" and "10^8" are superscripts (p. 1); "1.33", "0.95" (p. 1); "0.60",
  "1.48", "1.69", "about 7.5", "2.6" (p. 3); "~8" and the "34 Å" dimension line of Fig. 3C (p. 5).
  No transcription error; no printed value changed.
- The three models (`filter_voltage_fraction` p. 6, `mean_ion_spacing` p. 7, `aromatic_cuff_count`
  pp. 7-8) match the words as printed; the paper prints no equation. No `model.py` changed.
- No printed result of a model is left uncompared. Looked for and found none: the paper computes
  nothing else from its own numbers. The top of the cavity at ">50% of the physical distance"
  (`tea_physical_distance`, p. 6) is not derived in the paper from the 18 Å and ~10 Å segments
  (p. 2), so no model was written for it (`q_pore_segments` already says no relation is claimed).
- `added.yaml` stays empty: no model needs an input the paper leaves out.
- No new open question: the doubts found (33 against 35 residues removed, pp. 1 and 9; the Rb+/Cs+
  origin of the 7.5 Å, pp. 3-4; the spacing convention, p. 7; the unstated outer-vestibule drop,
  p. 6) are all recorded already.
- `references.yaml`, `ref-3` (p. 8): the entry holds four works, the first of which (Armstrong and
  Binstock 1965) is the corpus record armstrong1965. `source` takes one record and the entry is
  four works, so it is left without `source`; `q_xval_armstrong1965_none` names the link.

### Disagreements
- None with the earlier readers' judgements.

## Repairs for cross-record comparison

### For every record
- **1. Registry mapping**: all 21 quantities already carry `canonical_none`. Checked each again
  against the 55 entries of `corpora/action_potential/quantities.yaml`, the ten new ones included:
  none is a quantity of this record, which holds structural lengths, counts, radii, a permeability
  ratio, a throughput and fractions of the membrane voltage. `k_concentration` (pp. 7, 9) stays
  unmapped: a crystal solution has no inside or outside. `subunit_number` (p. 1) is not
  `gating_exponent`: a counted protein subunit is not the power of a gating variable. No
  `convention` to declare: no quantity is mapped, and no signed potential or current is printed.
  Nothing changed.
- **2. Conditions on the datum**:
  - `ion_separation_p3` (p. 3; note 24, p. 9): added `conditions: {k_concentration: "150 mM"}`,
    the 150 mM RbCl or CsCl of the soaks the difference maps come from; before, it was only in
    the note. The note now says the condition is the replacing cation's concentration.
  - `inner_peak_sep_p3` (p. 3; note 24, p. 9): added `conditions: {k_concentration: "150 mM"}`
    (150 mM RbCl; the two peaks are in the Rb+ map only) and a note saying so.
  - Temperature: not added to any datum. The paper prints no temperature of the diffraction
    measurements (crystals "flash-frozen ... to a stream of boiled-off nitrogen", Table 1 caption,
    p. 4, with no number); the only temperature printed is that of crystal growth, 20 °C (note 24,
    p. 9), which is not a condition of a measurement in the record.
  - The resolution of the difference maps (4.0 Å for Rb+, 5 Å for Cs+, p. 3) is not put on
    `ion_separation_p3` as a condition: the value is printed once for both maps.
  - No specimen label is printed (as the third reading found).
- **3. Model inputs**: no `model.py` holds a condition as a fixed number. The 100 of
  `filter_voltage_fraction` is the whole voltage in percent, and Avogadro's number and the unit
  factors of `mean_ion_spacing` are constants, not conditions. Nothing changed.

### Particular points
- No point of the list names doyle1998. The record has no class labels, so nothing maps to
  `excitability_class`.
- **Role of models that reduce data** (pp. 7-8): `aromatic_cuff_count` changed from `role: model`
  to `role: processing`. It adds up the paper's own counts from the structure (four Tyr, two Trp
  per subunit, four subunits) and predicts nothing; as a `model` its output, a
  `residue_count_per_channel`, could be listed as predicting `tyr_count_p7`, a different count
  under the same quantity. `cmp_aromatic_cuff` is unchanged. The `model.py` was not touched.
- `filter_voltage_fraction` (p. 6) left as `role: model`: it is also arithmetic on a measurement
  (ref. 15's 20%), but it carries an assumption about where the rest of the voltage drops
  (`q_filter_voltage_assumption`) and the paper states its result as a claim about the channel.
  `mean_ion_spacing` (p. 7) is a model of a solution, not a reduction of the paper's data.
- No model has two inputs of one canonical quantity.

Validator after the changes: SOUND, 0 errors, 0 warnings.
