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
