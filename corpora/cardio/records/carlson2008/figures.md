# Figures of carlson2008

All readings use the record's own code (`figures/*.py`) on 1200 dpi renders of the PDF page.
Each axis is calibrated on the box spines, which sit exactly at the labelled axis ends, plus
the inward ticks; the misfit of the ticks against the fit is below a pixel in every panel and
is part of each interval. Every reading was checked with `boxgraph figure check`, and its
overlay (`figwork/<reading id>.png`) shows the marks on the intended curve or symbol.
A second pass (2026-12-02) added the readings marked *new*. The first pass's readings and
data are unchanged.

- **Fig. 1 (p. 4)**: read (first pass): `fig1_passive`, `fig1_q60`, `fig1_q40`, `fig1_q20`,
  `fig1_noflow` (model curves) and `fig1_data_*` (Sun et al., Ref. 33). The axes are calibrated
  on the inward ticks (20-120 mmHg, 20-180 um). Each curve is identified by its order in the
  column at 125 mmHg and followed leftwards. Columns where a symbol, an arrow or a neighbouring
  curve covers the line are left unread. The symbols are read by shape after a morphological
  opening that removes the lines. The paper gives no legend, so the flow of each symbol is
  inferred from the symbols' order (question `q_fig1_symbols`). Symbols at 20 and 40 mmHg, and
  at 120 mmHg for the active flows, overlap and are left unread. No error bars are drawn.
- **Fig. 2A (p. 4)**: read (*new*), every curve except "Meta". The seven curves are told apart
  by line style, as the text names them (p. 4). Each is followed column by column from a seed
  the figure fixes, and dash gaps are bridged and interpolated with a widened interval. Columns
  where another line comes within a line width are left unread. This includes the knot at
  (100 mmHg, 1.0) where all curves meet, and the steep run below 40 mmHg where they coincide.
  - `fig2a_passive`: the thin straight solid line, 45-110 mmHg. It is compared with
    `network_constant_activation` at A = 0 (`cmp_fig2a_passive`).
  - `fig2a_myo`: the dash-dot line, 20-190 mmHg. It is compared with `network_myogenic_shear`
    with shear held at control (`cmp_fig2a_myo`).
  - `fig2a_myoshear`: the long-dash line, 45-195 mmHg. It is compared with
    `network_myogenic_shear` with shear active (`cmp_fig2a_myoshear`).
  - `fig2a_shearmeta`: the medium dash, read on a mask without the long connected pieces,
    45-70 and 120-190 mmHg.
  - `fig2a_myometa`: the thin solid curve, 45-80 and 120-195 mmHg.
  - `fig2a_all`: the heavy curve, read on a morphologically opened mask (a 15 px square removes
    the thin lines), 20-195 mmHg.
  - The last three need the metabolic model of Ref. 1, which is not runnable here
    (`q_metabolic_unstated`).
  - Left out: the dash-double-dot "Meta" line. It runs along the heavy line from 40 to 170 mmHg,
    and its few dashes clear of the heavy line touch the "Meta" arrow, so it cannot be followed
    apart from them.
  - This reading answers the audit question `q_audit_fig2a_unread`: the reconstructed network is
    now tested over the whole pressure range, not only at the Table 3 ratios. All three
    comparisons come out reproduced:
    - passive: within 0.06;
    - myogenic: within 0.01 at every pressure;
    - myogenic + shear: within 0.01 up to 120 mmHg, with the model rising up to 0.046 above the
      drawn curve by 195 mmHg.
- **Fig. 2B (p. 4)**: read. The five thin constant-activation curves were read in the first
  pass (`fig2b_A0` ... `fig2b_A1`; each is identified by its order where it crosses perfusion
  1.25). *New*: `fig2b_all`, the heavy all-response line, read with the Fig. 2A heavy-line code
  at the same pressures as `fig2a_all`. The two readings of the same curve agree to within about
  0.006 (`cmp_fig2a_fig2b_all`, consistency).
- **Fig. 3 (p. 5)**: read. The first pass read only MAP = 100 mmHg (`fig3a_act` ... `fig3d_shear`),
  which `control_state` reproduces. *New*: the whole curves, 20-190 mmHg, in
  `fig3a_act_full`, `fig3a_diam_full`, `fig3b_act_full`, `fig3b_diam_full`, `fig3c_meta_full`,
  `fig3c_myo_full`, `fig3c_shear_full`, `fig3d_meta_full`, `fig3d_myo_full` and
  `fig3d_shear_full`.
  - Diameters use the right axis (50-130 um in A, 10-35 um in B).
  - Each curve is seeded by its rank in a column clear of the labels and arrows: 180 mmHg in A
    and B, and 120 or 170 mmHg in C and D. From there it is followed through the crossings and
    vertices.
  - In D, Cmyo T and Cshear tau run together above 140 mmHg; both are left unread there.
  - At 100 mmHg the new readings repeat the first pass's values (for example 65.3 um and
    14.8 um).
  - Away from 100 mmHg the curves rest on the metabolic model of Ref. 1, so no run produces them.
- **Fig. 4 (p. 6)**: read (*new*), the measured symbols of the four series, one reading per legend
  entry: `fig4_dirnagl1990` (circles, Ref. 7), `fig4_mackenzie1979` (upward triangles, Ref. 21),
  `fig4_mackenzie1976` (squares, Ref. 22) and `fig4_harper1984` (downward triangles, Ref. 12).
  - Lines and lettering are removed by an opening with a disc wider than any stroke. The four
    legend symbols serve as templates.
  - Each blob is matched greedily by intersection-over-union, so two touching symbols are
    separated. Circle against square is decided by the filled corners.
  - Blobs of three or more symbols drawn over one another are left unread. These are the clumps
    near 75-130 mmHg and perfusion 1.0. The downward triangle drawn over the circle at about
    198 mmHg is not separated either.
  - Every matched symbol has IoU 0.93-1.00, and the overlay shows each on the right shape. No
    error bars are drawn.
  - No comparison is made: the paper says these data agree with the all-response curve, which
    needs the model of Ref. 1. The myogenic and myogenic + shear curves are not what the paper
    offers as an account of them. The data stay recorded for models in other records.
  - The model curves of Fig. 4 repeat Fig. 2A ("as in Fig. 2A") and are not read again; the
    symbols cover them.
- **Fig. 5 (p. 6)**: read (*new*): `fig5_M30`, `fig5_M20`, `fig5_M10` and `fig5_M1`.
  - The curves are told apart at 190 mmHg, right of the labels, in label order. Each is followed
    leftwards until it joins the common low-pressure line, which is left unread.
  - They need the metabolic model of Ref. 1.
  - The readings show that the curves are not 1 at 100 mmHg, although the caption says so: they
    are 2.00, 1.64, 1.12 and 0.25. See the new question `q_fig5_normalization`, which also bears
    on `q_tissue_type`.
- **Fig. 6 (p. 6)**: a schematic with no values.
