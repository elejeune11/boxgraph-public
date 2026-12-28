# Audit of mackinnon1991

Second, independent reading against the page images (PDF pp. 1-4). Figures were not read (left to the next job).

## Checked, no change

- data.yaml: every value checked against the page images. Fig. 1 legend constants 3.7, 6, 12, 19, 1,020 nM; 250-fold (p. 2); Table 1 (0.9, 0.49 ± 0.012, 3.8 ± 0.3; 0.8, 0.32 ± 0.024, 3.7 ± 0.3), 400 nM and U_mut = 0.73 ± 0.01 (p. 2); Fig. 3a legend n = 4, f_mut = 0.9, K_n = 1,020 nM, K_(n-2) = K_(n-1) = 19 nM, n = 3, 4, 5, "> 0.99" (p. 3); 12- and 9-subunit, K_i = 16 nM, 19 nM (p. 4). All digits, units and pages agree; no transcription error found.
- The printed uncertainties of Table 1 (± 0.3) follow from propagating the printed s.e.m. of U_mix and U_mut through the Eq. 5 left side (0.27 and 0.34); noted only, no comparison added (the paper does not say it propagated them).
- Models: Eq. 1, Eq. 2 (F_i = C(n,i) f_mut^i f_wt^(n-i)), Eq. 3, Eq. 4, Eq. 5 (both sides) and the Fig. 3a legend's R (i = n-2 to n-1) are entered as printed on pp. 2-4. Eq. 5 has no leading minus on the image, as q_eq5_sign_ocr already says.
- Models from words (inhibition_ratio, hybrid_fourfold, stoichiometry_two_weak) match the text of pp. 2 and 4.
- added.yaml is empty; the only unstated element, f_wt = 1 - f_mut, is recorded as the choice question q_fwt_definition. No other unstated input feeds a model.
- Printed results from models: all scalar results the paper derives (Table 1, 12 and 9, tail sums, 16 nM, 250-fold) are compared. The likelihood ratios (30, 10^5, p. 3) stay out, as q_likelihood_ratios explains; I agree.

## Changes

- questions.yaml, added q_Umut_25nM_computed (p. 3, Fig. 3b legend): U_mut at 25 nM was calculated from K_n = 1,020 nM, not measured, so that Fig. 3b point is part model. For the figure-reading job.

## Disagreements

- None.

## Re-read with the revised guide

Second audit (2026-12-21): all of data.yaml and all ten models were checked again against the page images of pp. 2-4 (PDF pages 2-4; the letter starts at the foot of page 1, which holds no value of the record). No transcription error was found: no printed value and no equation was changed. No model.py was edited, so no run is repeated and no result changes. The validator gives no warning of a printed constant inside a model's code. Figures were not rendered or read; figures.yaml, readings.json and relations.yaml are untouched.

Kind of value (`stat`, `n`, `spread`):

- Umix_09 (p. 2, Table 1): added `stat: mean` and `spread: {sem: "0.012"}` ("The values shown are the mean ± s.e.m. of seven to eight separate measurements"). `printed` is left as "0.49 ± 0.012"; the interval it is judged against is the same. `n` not entered: the paper gives "seven to eight", not a number for this row.
- Umix_08 (p. 2, Table 1): added `stat: mean` and `spread: {sem: "0.024"}`, as above; `n` not entered for the same reason.
- Umut_400 (p. 2, Table 1 legend): added `n: 8` ("eight determinations"). No `stat` and no spread kind: the paper does not say that 0.73 is a mean or what its ± 0.01 is.
- U_mut_fig3a, U_mix91_fig3a (p. 3, Fig. 3a legend): added `stat: mean` ("Each point corresponds to the mean of three to eight measurements"). `n` is not given per point; the standard errors are said to be smaller than the points and are not printed.
- nest_09, nest_08 (p. 2, Table 1): nothing added; the kind of their ± 0.3 is not stated for the computed column.
- questions.yaml, added q_spread_kinds_table1 (p. 2): says what was and was not entered above, and why.
- Fig. 1 points, Fig. 2b points, Fig. 3b points: the paper gives no kind of value, n or definition of the error bars for them; nothing added.

Which data set a value (`fitted_to`):

- K_wt_fig1 (p. 2, Fig. 1 legend): `fitted_to: [U_wt_fig1]` ("The data for wild-type and mutant are fitted according to equation (4)").
- K_mut_fig1 (p. 2, Fig. 1 legend): `fitted_to: [U_mut_fig1]`, same sentence.
- K1_fig1, K2_fig1, K3_fig1 (p. 2, Fig. 1 legend): `fitted_to: [U_mix11_fig1]` ("The data for the 1:1 mixture are fitted according to equation (1)").
- Kn1_fig3, Kn2_fig3 (p. 3, Fig. 3a legend): `fitted_to: [U_mix91_fig3a]` ("chosen to minimize chi^2 when n = 4", for the curve on the mixture data).
- K_one_wt_fig3a (p. 4): `fitted_to: [U_mix91_fig3a]` ("estimated from the inhibition curve in Fig. 3a").
- Kn_fig3 (p. 3): nothing added; the Fig. 3a legend prints 1,020 nM without saying which data it was fitted to there (the Fig. 1 legend's fit is on K_mut_fig1).

Specimen:

- None. The paper names no preparation: oocytes and patches carry no number or label on any page, so no `specimen` is entered on any datum or run.

Conventions:

- membrane_voltage, single_channel_current (p. 3, Fig. 2b): no `convention` declared. The paper does not state the sign convention of the patch voltage or the positive direction of the current. Added question q_convention_fig2b (kind `reading`) saying so. membrane_voltage keeps its `canonical: membrane_potential` from the first reading.
- No other quantity of the record is a potential, a current or a flux; the rest are concentrations, fractions and counts, which need no convention.

Registry:

- quantities.yaml: added `canonical_none` with its reason to the ten quantities the validator listed as unmapped (toxin_concentration, inhibition_constant, unblocked_fraction, mutant_subunit_fraction, subunit_number, stoichiometry_estimate, channel_species_fraction, inhibition_constant_ratio, unblocked_toxin_product, single_channel_current). The registry has none of them; its ttx_concentration is another toxin and is not mapped. No existing `canonical` was changed. For a person to decide: whether the registry should gain a single-channel current.

Printed constants inside `model.py`:

- None found. Every constant the paper prints (3.7, 6, 12, 19, 1,020 nM; n = 3, 4, 5; f_mut; 400 nM) is already a model input fed by a datum. The only numbers in the code are structural (the i = n-2, n-1 terms of the legend's R; bisection limits and counts).

Reaction schemes:

- None. The paper's models are equilibrium block (K_i/(K_i + [T])) and binomial mixing; it gives no states joined by transition rates, so no `scheme` is entered.

Ranges and referents:

- mixture_eq3_fig3 (pp. 2-3): added `referent` on n, fmut, Kn, Kn1, Kn2, each from the paper's own words (after Eqs. 2 and 3; Fig. 3a legend).
- mixture_eq1_n4 (p. 2): added `referent` on fmut and K0 to K4 (Eqs. 1-2; Fig. 1 legend).
- The other models' inputs get no referent: they are run with more than one kind of constant (mutant_eq4 with the wild-type and the mutant constant) or repeat the inputs above.
- No `range` on any input: the paper prints no bounds for a parameter. The n = 3 and n = 5 of the Fig. 3a legend are alternatives it tested, not the ends of a range, and are left as the data n_3 and n_5.

Disagreements in this pass:

- None with the first reader's judgements.

## Third reading (2026-12-22)

Independent re-reading of pp. 1-4 against the page images; figures were not rendered or read.

Checked, no change:

- data.yaml (pp. 2-4): every printed value read again on the page images: 3.7, 6, 12, 19, 1,020 nM and "around 250-fold" (p. 2); Table 1 rows 0.9 / 0.49 ± 0.012 / 3.8 ± 0.3 and 0.8 / 0.32 ± 0.024 / 3.7 ± 0.3, 400 nM, 0.73 ± 0.01 (eight determinations) (p. 2); n = 4, f_mut = 0.9, K_n = 1,020 nM, K_(n-2) = K_(n-1) = 19 nM, f_mut = 1, n = 3, 4, 5, "> 0.99" (p. 3); 12-subunit, 9-subunit, 16 nM, 19 nM (p. 4). No transcription error; no printed value changed.
- Models (pp. 2-4): Eqs. 1-5, the Fig. 3a legend's transformation and its R (i = n-2 to n-1), and the tail sum (i = n-2 to n) are as printed on the images. No model.py was edited.
- Printed results not yet compared: none found. The likelihood ratios 30 and 10^5 (p. 3) remain out for the reason q_likelihood_ratios gives; the scale bars of Fig. 2 (940 nA, 864 nA, p. 3) are not results of a model.
- added.yaml stays empty: no model needs a value the paper does not print (f_wt = 1 - f_mut is the choice question q_fwt_definition).

Disagreements: none with the first reader's judgements, apart from the model roles changed below as the repair notes ask.

## Repairs for cross-record comparison

Registry (point 1):

- quantities.yaml: every quantity already had `canonical` or `canonical_none`; none of the ten new registry entries (time, prepulse_potential, recovery time constant, onset delay, gating exponent, conductances, f-I slope, explained variance, excitability class) is a quantity of this paper, so no mapping was changed. `subunit_number` is not `gating_exponent` (a count of subunits, not the power of a gating variable) and stays `canonical_none`.
- membrane_voltage (p. 3, Fig. 2b), mapped to `membrane_potential`: still no `convention`. The source does not support one: the legend says only "membrane voltage" for inside-out patches and never states inside minus outside (q_convention_fig2b). Nothing changed; for a person to decide whether the mapping should stand without a convention.
- The paper has no class labels; nothing to map to `excitability_class`.

Conditions on the datum (point 2):

- quantities.yaml, added bath_potassium_oocyte (canonical external_potassium_concentration), pipette_potassium_patch (canonical external_potassium_concentration) and bath_potassium_patch (canonical internal_potassium_concentration). The paper prints "bath" and "pipette", not external and internal; the side follows from the configuration it names (whole oocyte; inside-out excised patch). Recorded as question q_solution_sides (new).
- Umix_09, Umix_08, Umut_400 (p. 2, Table 1), U_wt_fig1, U_mix11_fig1, U_mut_fig1 (p. 2, Fig. 1), U_mut_fig3a, U_mix91_fig3a (p. 3, Fig. 3a): added condition `bath_potassium_oocyte: "2 mM"` (p. 2, Methods: "The bath solution in all experiments contained (in mM) 96 NaCl, 2 KCl").
- I_wt_fig2b, I_mut_fig2b (p. 3, Fig. 2b): added conditions `pipette_potassium_patch: "2 mM"`, `bath_potassium_patch: "100 mM"` (p. 3, Fig. 2 legend), until now only in a note.
- U_mut_fig1 (p. 2), U_mut_fig3a (p. 3): added condition `mutant_subunit_fraction: "1"` for the pure mutant (p. 3, Fig. 3a legend: "Equation (4) transforms to the above equation with U_mix = U_mut, f_mut = 1 and R = 0").
- Umut_400 (p. 2): `mutant_subunit_fraction: "1"` was tried and taken out. This value is an input of the Eq. 5 runs (run_eq5_lhs_*, run_two_weak_*) beside a mixture's U_mix, and the validator then reads the two f_mut as disagreeing inputs and refuses cmp_nest_09, cmp_nest_08, cmp_n_alt_09, cmp_n_alt_08. The datum's note says it is the pure mutant.
- U_wt_fig1 (p. 2): no `mutant_subunit_fraction`; the paper never prints f_mut = 0 for the wild-type.
- Not added, because not printed: temperature (no page gives one for any measurement); a specimen label (none).
- Not added, although printed: the oocyte holding and test potentials (p. 2 Methods: interpulse potential "between -80 mV and -50 mV", test pulses "only up to 0 mV"; p. 3 Fig. 2a: holding -60 mV, tests -40 to 0 mV). They are printed without a sign convention, as ranges, and the Table 1 and Fig. 3 data do not say which value held for which measurement (q_solution_sides, q_convention_fig2b).

Model inputs and roles (point 3 and the matrix notes):

- No model.py holds a condition as a fixed number (no temperature, potential or concentration typed in code); nothing to declare.
- stoichiometry_eq5_lhs (p. 4, Eq. 5; p. 2, Table 1): `role: model` changed to `role: processing`. It reduces the paper's own measured U_mix and U_mut to the Eq. 5 expression; it predicts nothing.
- inhibition_ratio (p. 2): `role: model` changed to `role: processing`: a ratio of two fitted constants.
- stoichiometry_two_weak (p. 4): `role: model` changed to `role: processing`: it solves for n from the measured Table 1 fractions under the alternative the paper argues against, so it must not be listed as predicting another record's subunit number (the first reader's q_xval_doyle1998_none says the same).
- The other seven models stay `role: model`: they compute from parameters (Eqs. 1-4, the Eq. 5 right side, the tail sum, the one-quarter affinity).
- These three role changes are the one place this pass alters a first-reader entry that is not a transcription; they follow the repair notes' instruction to check every model. All comparisons keep their verdict inputs: no model.py changed.
- Inputs of one quantity made distinguishable by `description` (none is a canonical quantity, so the matrix was not ambiguous, but the ports now say which is which): stoichiometry_eq5_lhs and stoichiometry_two_weak (Umix, Umut), inhibition_ratio (Kmut, Kwt), mixture_fig3a_transform and stoichiometry_eq5_theory (Kn, Kn1, Kn2), mixture_eq1_n4 (K1, K2, K3), hybrid_fourfold (Kwt).

Validation: `boxgraph validate` gives SOUND (0 errors, 0 warnings) after these changes.
