# Audit of zagotta1994

Second reading of the record against the page images (pp. 2, 5-9, 12-14, 16-20, 24, 31-32, 38-39) and text.

## Checked, no change

- Every datum in data.yaml checked against the page image: Fig. 2 legend (p. 6: 25.5, 3.5, K0 = 1,700, L = 1,000 ... 0.1, n = 1.35, 1.72, 2.53, 3.55, 3.94, K0 = 1,200); Fig. 3 legend (p. 8: 420 exp(V/7.8), phi = 6.5; 440 exp(V/7.8), L = 5; 450 e^(V/7.5), L = 5, f = 10; 3 e^(V/14), 132 e^(V/17.6), 9.44); p. 12 and Fig. 5 B legend (1,140/s, 100 mV, 0.25; 2,800/s, 80 mV, 0.32); p. 13 (about 70% at -40 mV); p. 14 (22 mV, 1.16, ~0.4, 1.6, 6.4); pp. 16-17 (~2,000 s-1, about 1000 s-1, K_-100 = 0.0011, ~1,000 s-1, 60 mV, 190 s-1, 1.7 x 10^5 s-1); Table I (p. 18, all 13 entries and theta = 9.4); p. 19 (150 mV, 0.17); p. 24 (1,000, 100 mV); p. 32 (2.9, 3.5, 1.3 kcal/mol, 13 charges). No transcription error found: digits, signs, exponents, units and pages all agree.
- Every model checked against the printed equation: Eq. 3 (p. 5), Scheme II (p. 5), Scheme III weights 4K, 6K^2 phi, 4K^3 phi^3, K^4 phi^6 (p. 7), Scheme IV with Ci <-> Oi = L f^(i-5) (p. 9, detailed balance with the printed O row 4Kf, 3/2Kf, ...), Fig. 7 with 4 delta/theta (p. 18), Eq. 4 (p. 17), Eq. 5 (p. 31), Eqs. A1-A6 (p. 38). All are as printed; no change.
- added.yaml is empty; the only unstated input, RT/F, is taken from the paper's own Fig. 2 legend (25.5 mV) and is discussed in q_thermal_voltage. No disagreement.

## Added

- `K_m100` (p. 17): new model `equilibrium_efold_extrapolation`, run `run_K_m100_classA` and comparison `cmp_K_m100` (reproduction). The printed K_-100 = 0.0011 follows from the Fig. 3 class A constants, 420 exp(-100/7.8) = 0.00114; it was entered but never compared.
- `deact_efold_p14` (p. 14): the measured e-fold of the deactivation time constant (24 mV), with new model `efold_from_charge`, run `run_efold_delta_t1` and comparison `cmp_efold_delta_deact` (fit_quality) against z_delta of Table I (25.5/1.1 = 23.2 mV).
- `K1_classE_fig3`, `s1_classE_fig3`, `K2_classE_fig3`, `f_classE_fig3` (p. 8): the class E constants of the Fig. 3 legend (1,100 e^(V/6), 20, f = 10), as data only; the first reader's choice not to enter a class E model is kept. New quantity `pathway_coupling_factor`.
- `alpha0_t2` ... `z_CfO_t2`, `theta_t2`, `eta_t2` (p. 32): Table II of the Fig. 17 model (1010/0.32, 6.25/2.5, 3400/0.32, 8.5/1.1, 600/0, 3800/0.17, theta = 11.8, eta = 2 mV/e-), as data only. New quantity `electrostatic_offset`.

## New questions

- `q_K_m100_source` (reading, p. 17): the text speaks of Scheme I, but K_-100 matches the Fig. 3 class A (Scheme III) constants; Scheme I of Fig. 2 B would give 0.0013. Bears on q_classA_fig3_K0: K0 = 420 is used as printed by the authors here.
- `q_classC_f_bound` (unexplained_difference, p. 9): f must be "at least 20", yet the Fig. 3 class C model uses f = 10.
- `q_scheme_label_p9` (possible_error, p. 9): "the class B model in Scheme III" should be Scheme II.
- `q_hoshi_year` (reading, p. 14): "Hoshi et al., 1993" in the text vs 1994 in the reference list.
- `q_fig17_not_entered` (choice, p. 32): Table II entered as data only; the Fig. 17 model is not.

## Disagreements with the first reading

- None that change a value or a model. The first reader's choices (RT/F = 25.5 mV everywhere, no class E model, the Fig. 7 open-state weight multiplied by theta, L of Scheme IV on C5-O5) are consistent with the page images.
