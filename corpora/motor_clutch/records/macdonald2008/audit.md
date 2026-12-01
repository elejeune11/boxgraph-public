# Audit of macdonald2008

Second, independent reading against the page images (pages 2-13), 2026-11-29. Figures were not read
(left to the figure job).

## Checked, no change

- `data.yaml`, all 240 supplementary-table values (`s4_*`, `s6_*`, `s3_*`), p. 13: every digit, row and
  column matches the page image; the row order and column order (Theta_AC, Theta_actin, Theta_CB,
  Theta_base, kappa_actin, kappa_CB, kappa_base, sigma_Theta_f) are as printed.
- `F0_printed` (5 x 10^-11 N), `f1_printed` (10), `n_printed` (2), `sigma_printed` (0.0001),
  `A0_one`/`B0_one`/`C0_one`, p. 10; `kT_printed` (4.1e-21 J), p. 3 Table 1; `B_low_printed`,
  `B_high_printed`, `ACfrac_3t3_range`, `ACfrac_cho_range`, `turnover_3t3_max`, `turnover_cho_min`,
  `dACfrac_positive`, p. 11: all as printed.
- `clutch_kinetics_eq6`, Eq. 6 and the scalings, p. 10: all seven rate equations, the kappa, kappa_2A/2B
  and Theta_f groups and AC/Ctotal (p. 11) match the printed equations term by term and sign by sign;
  Eq. 6 is consistent with Eq. 1 (p. 9), and total actin A'+AC'+ACB'+AC*B' is conserved. Eq. 5 (p. 10)
  is as printed (with `AT_added`).
- Fig. 2 caption sets (p. 4) equal the 2nd 3T3 row of the Figs. 4/5/8 table and the 2nd CHO row of the
  Fig. 6/7a table, as `figures.md` says. The Fig. 4C/5C/5D caption set (p. 5-6) equals `s4_cho3`.
- Every CHO and 3T3 table set lies inside the Table 2 ranges (p. 4), and every 3T3 set has
  Theta_base <= 1 as the text says (p. 4).
- `added.yaml`: `gamma_added` and `AT_added` have a basis and real alternatives. No disagreement.

## Changes

- `clutch_kinetics_eq6` (p. 11, transcription): the specific turnover rate constant is printed as
  (Theta_base[AC'][B'] + Theta_actin[CB'][**B'**])/([ACB'] + [AC*B']); the record had [CB'][A'].
  Restored the printed form in `model.yaml` (equation) and `model.py`. Added
  `q_turnover_formula_misprint` (possible_error).
- New model `clutch_kinetics_eq6_turnover_corrected` (`variant_of: clutch_kinetics_eq6`), p. 11:
  the evident correction [CB'][A'], with its evidence (text definition, p. 11, and the formation terms
  of Eq. 6, p. 10). Runs `run_*_turnover_corr` for all 20 table sets and the 2 Fig. 7 caption sets, and
  comparisons `cmp_*_turnover_corr` against the same printed bounds.
- New data `fig7b_*` and `fig7c_*` (p. 8, Fig. 7B and 7C captions): the two example CHO sets, which the
  record named in `q_caption_sets` but did not run. Runs `run_fig7b`, `run_fig7c`, `run_fig7b_ligand`,
  `run_fig7c_ligand`, and comparisons `cmp_fig7b_*`, `cmp_fig7c_*` (AC/Ctotal window, turnover bound,
  ligand screen).
- New runs `run_s4_cho{1-5}_ligand`, `run_s6_cho{1-10}_ligand` and comparisons `cmp_s4_cho*_dACfrac`,
  `cmp_s6_cho*_dACfrac` (p. 11, p. 3): the CHO sets of Figs. 4-8 are said to have met every CHO
  criterion, the ligand screen included, which the record compared only for the Fig. 3 blue sets.
  Logged as `q_ligand_screen_on_table_sets` (reading).

## New open questions

- `q_n_description` (possible_error, p. 10): n is called the exponent "for myosin activity modulation",
  but it is the exponent of the reinforcement law Eq. 3 (p. 9; p. 8 says "adhesion strengthening").
- `q_kf_second_order` (possible_error, p. 9): the text says the reinforcement rate is first order in the
  stressed bonds, but Eq. 3 puts [ACB] in k_f and Eqs. 1/6 multiply by [ACB] again (second order).
- `q_ligand_difference_sign` (reading, p. 11): the screen's wording, read literally, is low-B' minus
  high-B'; the record's high minus low follows the rest of the sentence and Fig. 3. Agreed, recorded.

## Disagreements with the first reading

- None on values or added inputs. The source notes say three CHO sets miss; the audit's added
  comparisons (ligand screen on table sets, caption sets) may add misses, reported by the build.
