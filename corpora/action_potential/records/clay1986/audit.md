# Audit of clay1986 (second reading)

Checked against the page images, PDF pages 1-4: every value, sign, unit and page in `data.yaml`, Eqs. 1 and 2, the
scheme of p. 3 and its rates. No transcription error was found, and no existing entry was changed.

## Added

- `Ko_bulk_100`, `Ko_bulk_500` (p. 1): two external solutions of the Methods that were not entered; Fig. 4 B uses them.
- `run_ratio_100_300`, `run_ratio_50_500` (Fig. 4 B, p. 3): the ratio of Eq. 2 at the two pairs of concentrations of the
  figure. The existing `run_ratio_50_300` is at neither pair. There is no comparison yet: the measured ratios are only
  plotted, so they wait for the figure job.
- `Ko_4ms`, `run_ghk_tail_4ms`, `cmp_ghk_tail_4ms` (p. 2; currents p. 3): the check of Eq. 1 made for the 60-ms pulse,
  repeated for the shortest pulse. Entered as fit quality, because K_o was fitted to these currents.
- `q_ghk_tail_4ms` (p. 2): the 4-ms tail comes out below the printed range and the 60-ms tail above it.
- `q_fig4_protocol` (p. 3): the holding potential and the pulse before the tails of Fig. 4 are not printed.

## Disagreements with the first reader (recorded as questions, nothing changed)

- `q_Ki_alternatives` (p. 1, p. 2): K_i is an unstated input, but it is not in `added.yaml` and carries no alternatives.
- `q_removal_rule` (p. 3): the rule behind the ~20 ms removal time constant is inferred, not stated.

## Not checked

- The DOI in `source.yaml` is not printed on the pages.
- The figures were not read; this is left to the next job.
- The validator's one earlier warning (`run_fit_C8313` mixes pulses to +20 and 0 mV) is left: the paper's Fig. 3 pools both.
