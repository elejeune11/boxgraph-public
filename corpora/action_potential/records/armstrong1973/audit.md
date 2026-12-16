# Audit of armstrong1973

Second reading against page images 1-3 (2026-12-10). Figures were not rendered or read; that is left to the figure job.

## Values checked, no change needed

- Every datum in the first reading matches the page image in digits, sign, power of ten, unit and page: `charge_density_100` (about 300 e/um^2, p. 3), `charge_per_channel_hh` (six, p. 3), `channel_density_printed` (50, p. 3), `channel_density_chandler_meves` (less than 100, p. 1), `gating_peak_fig2` (0.13 pA um^-2, p. 2), `rise_time_fig2` / `rise_points_fig2` / `point_interval_fig2` (80 us, four points, 20 us, p. 2), `na_to_gating_ratio` (about 300, p. 2), `on_off_difference_exp1/2` (2 %, 8 %, p. 3), `ttx_conc` (2 x 10^-7 M, p. 1; the OCR reads "10- 7", the image shows 10^-7), `pulse_interval` (12 ms, p. 2), the window delays (10-30, 30, 20 us, pp. 1-2), the pulse counts (4,000 and 2,000), the holding potentials (-50, -70, -100 mV), the temperatures (3.5 degC and 2 degC, p. 2), `csf_internal` (550 mM, p. 2).
- `temperature_fig2`: the quote comes from the Na-current (lower trace) part of the Fig. 2 caption. The gating-current part reads "3S C" in the OCR, and the image shows 3.5 degC for it too, so the value holds for `gating_peak_fig2`'s conditions. No change.
- Models `channel_density` (Q/z, p. 3) and `rise_time` (n x dt, p. 2) match the arithmetic the paper describes in words. No change.
- References 1-7 (p. 3) match the image, including ref. 3's printed year 1965 (already a question, `q_ref3_year`).
- `added.yaml` is empty. The record needs no unstated input: both models use only printed values.

## Changes (additions only)

- Added `pulse_amp_fig2` (70 mV, p. 2): the pulse amplitude of the Fig. 2 gating trace.
- Added `pulse_amp_fig3_hold50` (80 mV, p. 2, Fig. 3b label "-50, ±80").
- Added `pulse_amp_hold100` (100 mV, p. 3): the pulse amplitude behind the 300 e/um^2 charge.
- Added `point_interval_fig1d` (10 us per point in the Fig. 1d test, p. 2).
- Added `window_delay_fig3d` (20 us after the *end* of the pulses, Fig. 3d caption, p. 2).
- Added `csf_internal_fig3d` (275 mM CsF, with 138 mM KF + 200 mM sucrose in the note; Fig. 3d caption, p. 2).
- Added `calib_fig1d_lower` (2.5 pA/um^2) and `calib_fig1d_upper` (0.05 pA/um^2) (Fig. 1 caption, p. 1), with a new quantity `current_density_calibration`.

## Disagreements and new questions

- `q_audit_fig3_panel_ids` (p. 2): ids `holding_fig3a` (-50 mV) and `holding_fig3b` (-70 mV) swap the Fig. 3 panels. On the page, panel a is "-70, ±70" and panel b is "-50, ±80". The values are right. The ids are kept, because renaming would delete data.
- `q_audit_fig2_window_arrow` (p. 2, possible_error): the text says the Fig. 2 window opened "at the arrow on the right", but the caption says the left arrow.
- `q_audit_amplifier_gain` (p. 1): Fig. 1a prints a gain of x2700. It is not in the OCR text, so it is not recorded as a datum.
- `q_figures_unread` gives its scale bars as "0.05 and 10 pA/um^2, 0.02 and 0.05 pA/um^2". These are the bars of Fig. 2 and Fig. 3; Fig. 1d's bars are 2.5 and 0.05 pA/um^2 (now data). Recorded here only; the question itself is not changed.
- No further printed model result was found to compare. The paper's only arithmetic is the 300/6 = 50 quotient, and that is already compared. The other claims (gating current about 100x faster than Schneider and Chandler's, TTX has no effect) are qualitative and print no numbers.
