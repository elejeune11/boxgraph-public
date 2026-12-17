# Audit of goldwyn2011 (second reading)

Second, independent reading against the page images of PDF pages 2-7. Figures were not re-read.

## Changes

- `sigma_current` (p. 6): added `conditions: {membrane_area: "100 um^2"}`. The paper prints the
  intensity "for a membrane area of 100 μm²"; the record left this condition out. The value (1.94)
  is unchanged.
- `q_audit_unchecked_mean_claim` (p. 5): new `reading` question. The paper says, without plotting it, that
  every noise model's mean open fractions agree with Eqs. 10-11. The record does not check this.

## Checked, no change

- `N_Na_100` 6,000, `N_K_100` 1,800, `area_100` 100 μm² (p. 5): match the page; the same numbers are
  repeated in the Fig. 2 caption (p. 6) and the Fig. 4 caption (p. 7).
- `N_Na_10` 600, `N_K_10` 180, `area_10` 10 μm² (p. 4): match the page; attributing them to ref-27 fits
  the text ("as shown in [27]").
- `sigma_current` 1.94 (p. 6): matches the page ("ξ_V(t) = 1.94 η(t)"); no unit is printed (q_sigma_unit).
- `spike_time_printed` 70 ms (p. 5, Fig. 1 caption): matches the page; the text on p. 6 gives "~70 ms".
- Settings that come from the paper: dt = 0.01 ms (Euler-Maruyama, p. 5), 5,000 repeated simulations
  (Fig. 1 caption), 500 spikes per estimate and ten repeats (Fig. 2 caption): all match the page.
- Eqs. 1, 1*, 1**, 2, 2* (p. 2), Eq. 3 (p. 3), Eqs. 5-9 (p. 4) and Eqs. 10-13 (p. 5) match the models'
  `equation` strings and code. Eq. 3 uses N_Na for m and h and N_K for n, as the text says. Eq. 9 prints
  S_K(V, x̄ + x̂); the code evaluates S at the deterministic values, which is what the text on p. 4 says the
  authors do. The model's equation string records both.
- HH rate functions in `binomial_open_stats/model.py`: checked term by term against HH 1952 in the
  depolarization-positive convention (α_n, β_n, α_m, β_m, α_h, β_h). They are correct.
- `added.yaml`: HH parameters (C 1, ḡNa 120, ḡK 36, gL 0.3, ENa 115, EK -12, EL 10.6) are the
  standard HH 1952 values in the convention of Fig. 1A. Their basis is stated and q_hh_parameters
  covers them.
- Fig. 4 (p. 7): the printed statements (step from 0 to 10 μA/cm² at 50 ms, dt = 0.005 ms, early spikes
  before 52 ms and late spikes after 53 ms, 500 spike times, 0.15 ms bins) rest on rates given only in [41].
  The not-runnable `vb_clay_conductance_noise` model and q_fig4_model cover them. No result to add.

## Disagreements and notes (no change made)

- The claim on p. 4 that Fox and Lu's method "accurately replicates spiking statistics for channel
  numbers as small as 600 Na+ and 180 K+" is a result of [27] and is not shown in this paper. The record
  uses these numbers only in the area-scaling consistency check, which is reasonable.
- Validator warnings left as they are. The added HH parameters have no alternatives. That was the first
  reader's choice, and the standard HH set has no real competing value for this paper. The ISI models
  are not refined; q_isi_refinement explains why. V_fig1a is used as the driving input, not as a result.
