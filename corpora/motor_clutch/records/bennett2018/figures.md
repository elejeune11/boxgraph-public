# Figures of Bennett et al. 2018: what was read and what was left out

All readings are by the record's own code (`figures/*.py`), at 1200 dpi, each checked on its overlay
(`figwork/<reading id>.png`). Error bars are SD ("In all figures values are given as the mean ± the SD",
p. 6); the SI captions say nothing else, so the same is taken for SI Figs. S3 and S7A.

## Read

First pass (shared method in `figures/_kit.py`: axes from the longest dark runs, ticks matched to the
printed labels and fitted by a straight line, misfit in every interval; bars, markers and curves by colour):
- Fig. 3A, 3B (cell area, circularity), 3C (cell area with integrin blocking, 12 bars), 3D (cell area vs mol % RGD-lipid, DOPC and DPPC).
- Fig. 4B: the model's actin flow vs ligand viscosity (compared with the reconstructed clutch model, cmp_fig4b_sim).
- Fig. 4C (actin flow, native and blebbistatin), 4D (VD1 cells).
- Fig. 5D (model adhesion size vs viscosity), 5E (FA area), 5F (pFAK), 5G (model adhesion size vs number of ligands, both lines), 5H (FA area vs mol %: only the points that are not covered by the other series; see q_fig5h_overlap).
- Fig. 6A (YAP ratio), 6B (myogenin), 6C (sarcomeric myosin).

Second pass (2026-11-26), panels the first pass left out:
- Fig. 2B, `fig2b_DOPC`, `fig2b_DPPC`: thickness histograms, every black bar (6 and 9 bars). The panel is a
  coarse raster (about 6 px per source pixel), so `figures/_hist.py` finds the axes itself: y ticks are
  the one-source-pixel marks left of the axis (the x axis line is the 0 tick), x ticks every 1 nm matched
  to 0-10; both fits have misfit 0 px (y) and about 1 px (x). Black pixels next to the red fit line are
  red-tinted by the raster's colour subsampling, so "dark" is red < 190, green and blue < 130. Where the red
  Gaussian crosses a bar top the interval is widened upward by the red line's thickness. The bar heights
  are multiples of 1/64 and 1/50 within reading error (n = 64, 50), a check on the calibration. Refitting a
  Gaussian to the bars read (model `thickness_gauss_fit`) gives 5.88 nm, SD 0.43 nm (DOPC) and 6.32 nm,
  SD 0.65 nm (DPPC), against the printed 5.9 ± 0.4 and 6.3 ± 0.6 nm (cmp_thickness_*; q_fig2b_fit_method).
- Fig. 2C, `fig2c_D`: the two diffusion-coefficient bars on the broken axis. `figures/fig2c_D.py` finds
  the two segments of the y axis and fits each to its own ticks (upper 2-5, lower 0-0.4 um^2/s). DOPC
  3.67 (upper part; SD bar to 4.62), DPPC 0.136 (lower part; SD bar to 0.20); the lower ends lie inside
  the bars and are mirrored. The printed text values 3.6 and 0.1 um^2/s (D_DOPC, D_DPPC) agree with these
  to their printed digits. The figure does not settle q_eq1_temperature: with the plotted means instead of
  the printed ones, Eq. 1 at 310 K still gives about 9.3e-11 Pa s m for DOPC, not 8.4e-11.
- SI Fig. S3, `figS3_area`: cell area on DOPC and LysoPC, two bars with SD bars (`_kit`, size scale s = 8
  because the SI panels are drawn with lines twice as thick; misfit 0.2 px). DOPC 401 um^2 here,
  363 um^2 in Fig. 3A (within either SD).
- SI Fig. S7A, `figS7a_native`, `figS7a_vd1`: FA size of native (VD1-negative) and VD1 cells on DOPC,
  DPPC and glass, six bars with SD bars (`figures/_s7a.py`: `_kit` with s = 8, the legend keys above the
  bars removed first, bars split by hue, the top outline re-read because `_kit` stopped at an anti-aliased
  edge; misfit 0.8 px). The axis is printed in um, not um^2 like Fig. 5E (q_figS7a_unit).
No model in the record predicts the measurements of Figs. 2C, S3 and S7A. They are recorded for
validation against a later paper's model.

## Left out

- Fig. 1, 4A (schematics), 2A (AFM images), 2D (schematic; its 12.9 nm is printed in the text), 4E, 5A-C
  (micrographs, kymographs), SI Figs. S2, S4, S5, S6, S7B, S8 (micrographs).
- SI Fig. S1A: a schematic force curve beside drawings of the tip; S1B, S1C: one representative FCS
  correlation trace each, dominated by noise at short times. These are single traces, not means, and the
  fitted diffusion times they would give are not printed.
- Fig. 5H, DOPC at 0.02 and 10 mol % and DPPC at 0.02 and 0.2 mol %: the markers are drawn over each other
  (q_fig5h_overlap). This pass leaves them as they were.
