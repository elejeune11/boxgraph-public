# Audit of white1985

Second reading against the page images of all 16 pages. Date: 2026-12-23. No page was rendered and no figure was read.

## Checked, no transcription error found

- `data.yaml`: every printed value agrees with the page image in digits, sign, unit and page. This covers Table AI (p. 14, all twelve parameters), the protocols (pp. 2, 7, 8, 12), the midpoints, Qmax, gmax, phi, channel density and charge per channel (pp. 6, 7), the time constants in the text (pp. 6, 8), the time to peak (p. 9) and the steepness of the foot (pp. 6, 14). The text layer loses "~", minus signs and "u" in several of these; the record has what the page shows.
- `sequential_steady_state` (p. 14): Eqs. A1a and A1b as printed, with z_i eV/2kT and the signs -W_A + and -W_B -, and the four rows of Table AI assigned to transitions 1, 2-13, 14 and 15. The other `sequential_*` models load it.
- `open_fraction_from_conductance` (p. 6, Eq. 2), `model_total_charge` (p. 14), `n4_gating_tail` (p. 10), `equal_time_constants` (p. 7), `charge_per_channel_from_density` (p. 6) and `midpoint_difference` (p. 1) follow the page.
- `added.yaml`: the model's temperature is not stated (p. 14) and has a basis and alternatives. `t_no_prepulse` is a zero duration that stands for "without" a prepulse (p. 12) and needs none. The choices of fitting window are settings and are recorded in `q_fit_window` and `q_foot_range`.
- Conventions: holding potential, junction potential, leak pulses and temperature (p. 2) are recorded, and `q_potential_convention` and `q_junction_potential` say what the paper leaves open.
- Three models were run directly with Table AI at 20 degC (`sequential_midpoints`, `sequential_on_time_constants`, `sequential_gating_peak`). The results bear out `q_model_against_data` on the midpoints and the ON time constants, and are the basis of `q_time_bars`.

## Changes

- `ref-neumcke1979` (p. 16): "Neumcke, B., W. Nonner" changed to "Neumcke, B. W. Nonner", as printed (the paper's misprint).
- Added the question `q_fig2_legend` (p. 4): the legend of Fig. 2 names Fig. 4 where Fig. 5 is probably meant.
- Added the question `q_simulations_not_shown` (pp. 10, 11): two simulation results given in words only, with no model printed.
- No datum, run or comparison was added. The printed results of the 16-state model (Fig. 8, the total charge) were already compared. Its single-channel record is a random trajectory with no printed value.

## Disagreements, recorded as questions and left as they are

- `q_time_bars` (pp. 4, 8, 9, 12): `q_fig8_time_scale` says nothing in the paper decides between a wrong bar and other barriers. The measured time constant and time to peak at 0 mV favour a wrong bar.
- `q_limiting_slope` (pp. 6, 14): the paper prints no formula for the 5-6 e-/channel; `limiting_slope_charge` could be marked reconstructed.
- `q_fit_lineage` (p. 12): `fitted_to` on Table AI leaves out Fig. 7, though its rising phase set the first step.
- `q_fig5_axons` (p. 8): the ionic and gating points of Fig. 5 may come from different axons; only `tauK_on_fig5` has a specimen label.

## For the figure job

- Figs. 2 and 7 (pp. 4, 9): measure the late time constants against the printed time bars and compare them with Fig. 5 at 0 mV (`q_time_bars`). By eye on the page image they look slower than Fig. 5, by an amount only a calibrated reading can give.

## Remaining warnings

- `Ig_fig7`, `t_peak_Ig` (p. 9): no quote, because the text layer of that page is scrambled (`q_fig7_quote`). Both were checked on the image.
- `t_no_prepulse`: no alternatives, as explained above.
