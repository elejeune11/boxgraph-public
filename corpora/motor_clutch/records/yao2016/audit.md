# Audit of yao2016

Second reading against the page images (2026-11-28). No figure was rendered or read.

## Checked, no change

- Table 1 (p. 6): `dxu_I`-`dxu_IV`, `ku0_I`-`ku0_IV`: digits, ± and exponents (10^-5, 10^-6, 10^-8) agree with the page image.
- Table 2 (p. 7): `L0_*`, `kf0_*`: all agree; `L0_R4R6_a` is 15.7 on the image (OCR "15. 7").
- Supplementary Table 1 (p. 15, image only): `si_Lc`, `si_ku0`, `si_dxu`, `si_kf0`, `si_dxf`, `si_dxf_domain2`, `si_Lc_domain3`: every cell, including the exponents, agrees with the enlarged page image.
- Methods inputs (p. 10): `r_fast`, `r_slow`, `persistence_printed` (printed "0.8 pN"; the nm reading is the first reader's, with `q_persistence_unit`), `r3_equilibrium_printed`; text values `fig6b_*`, `F_fig5b_48` (p. 6), `group_II_range`, `group_III_range` (p. 3), `dxu_range_results` (p. 5), `dxu_range_discussion` (p. 9), `fig6b_F_mean`, `fig6d_F_mean`, `fig6e_F_mean` (p. 7), `smfret_force` (p. 8): all agree.
- `bell_unfolding_rate` (p. 10): ku(F) = k0u exp(Δxu F/kBT) as printed.
- `bell_force_peak` (p. 10): density ρ = (k/r) exp{ΔxF/kBT + kBT k/(Δx r)[1 − exp(ΔxF/kBT)]} as printed; code agrees.
- `arrhenius_refolding` (p. 10): kf = k0f exp(∫Δxf dF') with no kBT and no minus sign, as printed; `arrhenius_refolding_kT` is a labelled variant. x_TS = L0 coth(F L0/kBT) − kBT/f as printed (see `q_xts_symbol`); unfolded chain Marko-Siggia.
- `r3_equilibrium_force`, `r3_equilibrium_force_kT`, `talin_rod_sim`: built from the printed laws; scope and added inputs are the first reader's choices and are left as they are.
- `added.yaml`: all four added inputs have a basis and alternatives.

## Changes

- Added datum `force_range_intro` (p. 3): the introduction's "average level of force ... in the range of 5–10 pN" from the in vivo trajectory simulations, a printed result the record did not have.
- Added comparisons `cmp_fig6d_vs_intro_range`, `cmp_fig6e_vs_intro_range` (consistency; pp. 3, 7): the printed Fig. 6d and 6e mean forces against that range.
- Added question `q_intro_range_fig6d` (overstated_claim, p. 3): Fig. 6d's printed 4.73 ± 1.69 pN lies below the stated 5–10 pN.
- Added question `q_fig6c_protocol` (unstated_input, p. 6): the "<10 pN at ~400 nm" claim of Fig. 6c has no stated protocol, so it is not run.
- Added question `q_xts_symbol` (reading, p. 10): the lower-case f in the printed x_TS formula, read as F by the models.

## Disagreements

- None with a transcription. No value or equation was entered differently from the page.
- Not changed, noted only: Group I's "unfolding peak located at ~5 pN" (p. 3) and group IV's ">21 pN" (p. 3) are not recorded as data; `q_group_I_density` explains why they are not compared. Table 1's "Counts" row (1, 4, 5, 2) is not a datum; `q_group_counts` uses it.
