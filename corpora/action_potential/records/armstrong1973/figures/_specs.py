"""Search boxes for the marks of each panel, in pixels of the reading's crop: (c0, r0, c1, r1)
for boxes, (r0, r1) for the band the trace lies in. The printed bar values are the labels beside
the bars (and the '0.4 ms' under the time bar). See _ab.py for the method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_ab", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_ab.py"))
AB = importlib.util.module_from_spec(_s)
_s.loader.exec_module(AB)

# Fig. 2 (p. 2), crop at 1200 dpi
FIG2_TBAR = (1350, 2500, 2000, 2600)
FIG2_ARROW = (690, 800, 760, 960)          # left arrow between the two traces
SPECS = {
    "fig2_gating": dict(
        ibar=(2650, 200, 2730, 540), ibar_value=0.05,          # '0.05 pA/um^2'
        tbar=FIG2_TBAR, tbar_ms=0.4, arrow=FIG2_ARROW,
        line=(900, 770, 2300, 800), band=(20, 805), half_spacing=13,
        exclude=[(1880, 290, 2760, 520),     # 0.05 pA/um^2 label and bar
                 (2830, 150, 2900, 300)]),   # stray dot above the trace end
    "fig2_na": dict(
        ibar=(2650, 1250, 2720, 1550), ibar_value=10.0,        # '10 pA/um^2'
        tbar=FIG2_TBAR, tbar_ms=0.4, arrow=FIG2_ARROW,
        line=(1400, 1050, 2980, 1090), band=(1060, 2400), half_spacing=4,
        exclude=[(1980, 1250, 2760, 1560)]),  # 10 pA/um^2 label and bar
}

# Fig. 3 (p. 2), crop at 800 dpi; one 0.4 ms bar, under panel d, for the figure
FIG3_TBAR = (1100, 3830, 1700, 3895)
SPECS.update({
    "fig3a": dict(
        ibar=(1620, 30, 1690, 340), ibar_value=0.02,           # '0.02 pA/um^2'
        tbar=FIG3_TBAR, tbar_ms=0.4, arrow=(230, 620, 290, 792),
        line=(87, 560, 1815, 600), band=(0, 720), half_spacing=12,
        exclude=[(1040, 30, 1700, 340), (370, 610, 850, 700)]),
    "fig3b": dict(
        ibar=(1630, 1130, 1700, 1440), ibar_value=0.02,
        tbar=FIG3_TBAR, tbar_ms=0.4, arrow=(240, 1080, 300, 1215),
        line=(84, 1020, 1829, 1050), band=(820, 1800), half_spacing=12,
        exclude=[(1030, 1130, 1700, 1440), (400, 1630, 820, 1740), (0, 820, 60, 900)]),
    "fig3c": dict(
        ibar=(1630, 2030, 1700, 2340), ibar_value=0.05,        # '0.05 pA/um^2'
        tbar=FIG3_TBAR, tbar_ms=0.4, arrow=(240, 2740, 290, 2880),
        line=(262, 2705, 1823, 2730), band=(1830, 2960), half_spacing=12,
        exclude=[(1040, 2030, 1700, 2340), (400, 2740, 1000, 2860)]),
    "fig3d": dict(
        ibar=(1650, 3440, 1710, 3740), ibar_value=0.05,
        tbar=FIG3_TBAR, tbar_ms=0.4, arrow=(250, 3180, 290, 3320),
        line=(99, 3110, 1833, 3155), band=(2995, 3990), half_spacing=12,
        exclude=[(1040, 3440, 1720, 3750), (1100, 3830, 1700, 3900), (430, 3870, 920, 3990)]),
})

# Fig. 1d (p. 1), crop at 1200 dpi; no thin line: zero is the trace level before the window opened
FIG1_TBAR = (1550, 1610, 2430, 1660)
FIG1_ARROW = (530, 730, 600, 930)
SPECS.update({
    "fig1d_sum": dict(
        ibar=(3480, 30, 3550, 560), ibar_value=0.05,           # '0.05 pA um^-2' (caption)
        tbar=FIG1_TBAR, tbar_ms=0.4, arrow=FIG1_ARROW,
        segment=(200, 640, 530, 720), band=(300, 720), half_spacing=12),
    "fig1d_rc": dict(
        ibar=(3480, 880, 3550, 1450), ibar_value=2.5,          # '2.5 pA um^-2' (caption)
        tbar=FIG1_TBAR, tbar_ms=0.4, arrow=FIG1_ARROW,
        segment=(200, 1230, 570, 1310), band=(950, 1560), half_spacing=6),
})


def read(name, image, at, mode="chain"):
    return AB.Panel(image, SPECS[name]).read(at, mode, name)
