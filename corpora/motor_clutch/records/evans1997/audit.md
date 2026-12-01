# Audit of evans1997 (second reading, 2026-11-26)

Checked every value in `data.yaml`, every model equation, the added input, the questions and the
references against the page images (pp. 1, 4-7, 11-13) and the text of all 15 pages.

## Values (data.yaml): no transcription errors found
- `Eb_fig6`, `n_fig6`, `Eb_fig7` (p. 11), `Eb_fig8`, `n_fig8` (p. 12): 5, 4, 5, 5, 4 as printed in the captions.
- `fi_1d_hydro_ipl` ≈ 0.003, `fi_1d_harmonic` ≈ 0.18 (p. 11), `fi_3d_hydro` ≈ 1.5, `fi_3d_constant` ≈ 0.32 (p. 12): match the page images.
- `fold_1d_to_3d` 300 (p. 14): matches.
- `gamma0` ~2 x 10^-11 N s/m (p. 11; same value repeated p. 12): exponent -11 confirmed on the image (OCR "10-\"").
- `D_printed` 2 x 10^8 nm^2/s, `xaxts_printed` ~0.1 nm^2, `tD_printed` ~500 ps, `rate_trap_printed` ~10^12 pN/s, `rate_md` ~1.3 x 10^12 pN/s, `t_md` ~350 ps, `f_md` ~450 pN, `ks_grubmuller` 2800 pN/nm (p. 12): match.
- `f_barrier_level` ~280 pN (p. 11), `ell_printed` ~0.04 nm, `t_local_printed` ~8 ps (p. 13): match.

## Models: all match the printed equations
- `bell_offrate` (p. 1): nu ~ omega0 exp[-(Eb - f x_beta)/kBT], as printed.
- `offrate_ipl_constant` (Eq. 7, p. 4): dEb, lb = [2pi/(n+1)nEb]^1/2 (f_inf/f)^((n+2)/2(n+1)) and f_inf = nEb as printed.
- `offrate_ipl_hydro` (Eq. 8, p. 5): x_ts', dEb, lb and f_inf' = nEb - 1 as printed; reading ln(1 + 1/f·x_ts') as ln(1 + 1/(f x_ts')) is the natural one.
- `offrate_harmonic` (Eq. 9, p. 5): exponent and lb ~ I1(1 - f/f_inf) + 1/f as printed; the Dawson-function form of I1 is exact for the printed integrand (checked).
- `offrate_harmonic_small_force` (p. 5), Eqs. 12-13 (p. 7) in `strength_*` and `rate_*`: as printed. Eq. 10a (p. 6) prints nu ~ (fi/fbeta + f/fbeta)^b, which supports the reconstructed nu(f + fi) as a reading; the reconstruction marks are the first reader's and are kept.
- `diffusivity_einstein`, `diffusive_time`, `rate_over_time`, `force_ramp`, `spring_fluctuation`, `local_diffusion_time`, `repulsion_ratio`: as printed or as the words state.

## Added inputs
- `kT_added` (4.1 pN nm, alternatives 4.28, 4.0): basis and alternatives are adequate. No other unstated input found.

## Changes made
- Added datum `f_ultrafast_threshold` (f_inf' = 280 pN, p. 13), model `strength_ultrafast` (f* ~ (f_inf' tD df/dt)^1/2, p. 13, `prefactor: unknown`), run `run_ultrafast_md` and comparison `cmp_ultrafast_md` (validation against the MD rupture force, p. 12). This was the one printed closed-form law with inputs printed in the paper that the record did not compare.
- Added question `q_critical_rate_criterion` (reading, p. 8): the paper's stated criterion fi/(df/dt) ~ 1/nu(fi) linking fi to the critical rates is not used by the record; Fig. 5 critical rates would allow that check.
- Added question `q_bfp_range` (unexplained_difference, pp. 6 and 13): BFP loading-rate range printed as 1-10^3 pN/s on p. 6 and 10-10^3 pN/s on p. 13.
- Added question `q_ultrafast_prefactor` (reading, p. 13): what the new comparison does and does not test.

## Disagreements
- None with the first reader's values, models or choices.

## Not added, and why
- fbeta for the inverse power law (p. 4) and for the harmonic well (p. 5), f_inf' = f_inf(1 - 1/Eb^1/2) (p. 6), the crossover rf > ~exp(Eb) (p. 9): the paper prints no numbers for them; any check runs through the figure readings (next job).
- "eight orders of magnitude" between ~10^12 and 10^4 pN/s (p. 2) and ">10^-3 s" for a 100 pN ramp at 10^4-10^5 pN/s (p. 6): bare orders of magnitude and bounds, which get no verdict.
- SMC settings (Eb = 80 pre-equilibration, 3 < Eb < 7, 55 loading rates, 200 runs, p. 8): the SMC algorithm is not a model in this record.
