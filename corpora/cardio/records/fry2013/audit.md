# Audit of fry2013

A second, independent reading of Fry, Roy & Secomb 2013 (PDF pp. 1-13) against the record,
on 2026-12-02. Figures were not re-read; the next job does that.

## Checked, no change

- `data.yaml`: every printed value checked against the page images of pp. 3-9 and 12 (the
  counts 125, 12, 137, 32, 93, six, two, four, 143; the 25 and 12.5 cells/sec; the Table 1
  values on p. 6, including the minus sign on `c_tone_range` (-0.908) that the text layer
  drops; the 18.8 um and 500/mm2 on pp. 5-6; the 100 and 20 mmHg on p. 6; the 10, 1.49, 1,
  66, 100 and 12.91 mmHg, 2.9-3.8 um, 200 sec and 800 steps on p. 7; the 32, 11 and 19 on p. 7;
  27, 21.6%, 26%, 85, 107, 125, 18, 16%, 98, 114 and 13% on p. 8; 25%, the hypoxic fractions
  and "about 10 mmHg" on p. 9; "almost 80%" and "about 25%" on p. 12). All agree in digits,
  sign, unit and page. No transcription errors found.
- `network_regulation` (p. 4-7): Eqs. 1-11 as written in `equation` agree with the page images,
  including the minus signs in Eqs. 3, 4 and 5 that the text layer drops. Eq. 11 follows from
  Eqs. 1 and 4 with T = Ttotal = P Dc/2 and A = Atotal (checked by hand).
- `cact_power_law` (p. 5, Fig. 3 caption; Table 1, p. 6): Cact = 1.30 D0^1.48 as printed.
- The count and percentage models (`network_totals`, `reference_state_counts`, `union_counts`,
  `percent_increase`, `flux_threshold`) follow the paper's words on pp. 3-4, 7-8 and 12.
- `added.yaml` is absent: none of the runnable models needs an input the paper does not state.
  The unstated inputs of the core model are listed in `q_network_not_given`.

## Changes

- `diameter_rms` (p. 7): note added that the page prints "±1.2 um"; the value is unchanged.
- Added `t_average_window` (p. 7): final values are averaged over 100 to 200 sec.
- Added `stone_near_max_dilation` (p. 7): Stone set to -1000 (the minus sign is on the page
  image; the text layer drops it).
- Added `hypoxia_threshold` (p. 9): tissue is hypoxic where PO2 < 1 mmHg.
- Added `caps_per_unit_discussion` (p. 9): "around 20" capillaries per microvascular unit, and
  the comparison `cmp_caps_per_unit` (consistency) against 93/6 from `run_network_totals`; the
  paper calls its "about 15" (p. 4) similar to that number. Approximate, so no verdict.
- Added `recruit_capacity_literature` (p. 12): recruitment capacity of 100 to 200% from Honig
  et al. 1982 and Lindbom 1983, against which the paper sets its own "about 25%".
- Added quantities `tone_signal`, `averaging_time`, `hypoxia_po2_threshold`.

## New open questions

- `q_eq8_vs_words` (possible_error, p. 6): the text says Sloc is proportional to M0 - M, which
  by Eq. 7 is M0 P0/(P0 + p); Eq. 8 as printed lacks the factor M0.
- `q_cact_extrapolation` (choice, pp. 5-6): the Cact power law is fitted to D0 of about
  40-110 um and used for D0 of 8-20 um.
- `q_table1_diameter_laws` (reading, p. 6): the D0-dependent laws of Table 1 (Cmyo, Cpass,
  C'pass, C'act, C''act) are not entered as data; their minus signs are only on the image.
- `q_low_demand_hypoxia` (reading, p. 9): "less than 1% hypoxia in all cases" for M0 <= 2 is
  not entered (a one-sided bound) and not checked against Fig. 7C.

## Disagreements and things left as they are

- `recruit_capacity` (p. 12): the record's `reference_state_counts` takes capacity as
  nonflowing/flowing = 27/98 = 27.6%, which the paper's "about 25%" brackets only loosely;
  27/125 = 21.6% is the other reading. The value is approximate and gets no verdict; the first
  reader's choice is kept.
- `relations.yaml` stays empty. The paper builds its regulation model on Carlson et al. 2008
  and Arciero et al. 2008 and its oxygen solver on Secomb et al. 2004 (both in this corpus),
  and its hemodynamics on Pries et al. 1996 and Pries & Secomb 2008 (not in the corpus; it does
  not cite Pries 1990, 1992 or 2005). Its own model is not runnable, so no testable stated
  relation can be written; the links are recorded as `from_source` on the parameters and as
  `described_from: ref-carlson2008` on the model, for the cross-paper relation job.
- The 22 validator warnings are printed results of the non-runnable network model (Figs. 4, 7
  and the variable-HD hypoxic fractions), which cannot be compared with a run; they were there
  before the audit.
