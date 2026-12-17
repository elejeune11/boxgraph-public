# Audit of brette2015 (second reading)

Auditor: boxgraph-auditor (agent), 2026-12-16. I checked every datum and model against the page images (pp. 3, 5-10) and searched the text of all pages for numbers.

## Data checked: no transcription errors
- `span_twice_ka`, `p_open_low`, `p_open_high`, `span_about_12mV`, `ka_about_6` (p. 5): "about 12 mV", "27% to 73%", "twice the Boltzmann activation slope ka, which is about 6 mV" all match the page image. `ka_about_6` cites refs 16 and 17. `from_source` names only ref-16, which is acceptable and was left unchanged.
- `hh_curvature_approx_6`, `curvature_measured_order_1` (p. 5): "ka ≈ 6 mV" and "on the order of 1 mV" match. The OCR drops the ≈, but the image shows it.
- `sharpness_factor_1` (p. 6): "sharpness factor of 1 mV" matches.
- `cutoff_ratio_order` (p. 7): "one order of magnitude lower" is in words, and recording it as bare `10^1` is correct.

## Models checked: they match the paper as printed
- `boltzmann_span_fractions`, `boltzmann_span_from_fractions`, `span_voltage`, `cutoff_ratio`, `hh_exp_curvature`: all are `from_words`. The paper prints no equations for them, and each model matches the wording on pp. 5 and 7.
- `coupling_identity` (p. 9): "f(Va) = (Va-Vs)/Ra" matches the image. It is correctly not runnable.

## Results not yet compared
- None in text. The only remaining plotted check is Fig. 5E (see `q_fig5e_span_check`), which belongs to the figure job.

## Added inputs
- `u_below_half_activation` (p. 5): has a basis and the alternatives -10 and -30 mV. The printed value is approximate, so no verdict depends on it.

## Questions added (no data, model or question changed or deleted)
- `q_fig3c_axonal_current` (p. 9, possible_error): the text points to Fig. 3C for the somatic voltage-clamp axonal current. That figure is Fig. 3B.
- `q_fig5c_caption_left` (p. 10, possible_error): the Fig. 5C caption says "left" twice. The 40 µm case is on the right.
- `q_fig5d_line_count` (p. 10, reading): the caption says "5 lines" for Vs from -60 to -47.5 mV. The panels seem to show six, so the figure job should count them.
- `q_curvature_gate_exponent` (pp. 3, 5, reading): the curvature equals ka only when ka is the slope of the channel-level activation. With m^3 kinetics and a per-gate ka, the curvature would be ka/3. This is a disagreement in the form of a question, not a change.
- `q_fig5e_span_check` (p. 10, reading): the dotted lines at m ≈ 0.27 and 0.73 in Fig. 5E allow a plotted check of the 12 mV span.
