"""The plotted points of Figs. 3A, 4, 5 and 6B: axes, rough marker positions (px in the crop) and reading."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_common", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_common.py"))
C = importlib.util.module_from_spec(_s)
_s.loader.exec_module(C)


def _px(k, pts):
    """rough positions noted on a view of the crop reduced k times"""
    return [(x * k, y * k) for x, y in pts]


# ---- Fig. 3A
K3 = 4000 / 2072
F3 = {
    "a": [(344, 1655), (433, 1655), (664, 1612), (712, 1571), (985, 1052), (1080, 796), (1166, 604), (1257, 328), (1349, 284), (1438, 230)],
    "b": [(343, 1661), (432, 1656), (529, 1664), (617, 1659), (756, 1396), (804, 1383), (851, 1214), (892, 1269), (938, 1088), (986, 1077),
          (1034, 885), (1081, 706), (1168, 544), (1258, 310), (1348, 223), (1440, 208), (1531, 204), (1621, 242), (1712, 213), (1804, 220), (1898, 224)],
    "c": [(528, 1655), (620, 1650), (711, 1547), (805, 1416), (849, 1342), (897, 1341), (944, 1249), (983, 1149), (1029, 1039), (1080, 950),
          (1118, 651), (1169, 637), (1258, 293), (1352, 342), (1441, 197), (1535, 279), (1622, 209), (1712, 190), (1804, 204), (1900, 205)],
}


def fig3a(image, which):
    d = C.dark_mask(image)
    k = K3
    ax = C.Axes(d, 1667 * k, 166 * k, (int(1050 * k), int(1980 * k)), (int(260 * k), int(1600 * k)),
                [(993 * k, -50), (1446 * k, 0), (1907 * k, 50)],
                [(203 * k, 1.0), (566 * k, 0.75), (933 * k, 0.5), (1298 * k, 0.25)], y_zero=0.0)
    seeds = _px(k, F3[which])
    if which == "a":
        return _triangles(d, ax, seeds)
    R, ms = C.markers(d, seeds, "solid" if which == "b" else "open", 31, stroke=9, win=12)
    hidden = {i: (12.0 if s < 0.3 else 6.0) for i, (_, _, s) in enumerate(ms) if s < (0.85 if which == "b" else 0.75)}
    return C.points(ax, ms, "solid circle (method b)" if which == "b" else "open circle (method c)", hidden)


def _triangles(d, ax, seeds):
    """Solid triangles pointing up, about 64 px wide and 62 high: best match of a filled triangle, centred
    on its bounding box; one that overlaps a circle keeps a wider interval."""
    import numpy as np
    from scipy.signal import fftconvolve
    hw, hh, m, win = 32, 31, 40, 12
    y, x = np.mgrid[-m:m + 1, -m:m + 1]
    half = hw * (y + hh) / (2.0 * hh)
    ink = (np.abs(y) <= hh) & (np.abs(x) <= half)
    blank = ((np.abs(y) <= hh + 6) & (np.abs(x) <= half + 8)) & ~((np.abs(y) <= hh + 2) & (np.abs(x) <= half + 3))
    k = ink / ink.sum() - 0.5 * blank / blank.sum()
    ms = []
    for c, r in seeds:
        c, r, M = int(round(c)), int(round(r)), m + win
        P = np.pad(d.astype(float), M)[r:r + 2 * M + 1, c:c + 2 * M + 1]
        s = fftconvolve(P, k[::-1, ::-1], mode="valid")
        j = np.argwhere(s >= s.max() - 0.01).mean(axis=0)
        ms.append((c + j[1] - win, r + j[0] - win, float(s.max())))
    return C.points(ax, ms, "solid triangle (method a)", {i: (12.0 if q[2] < 0.8 else 4.0) for i, q in enumerate(ms)})


# ---- Fig. 4
K4 = 4630 / 2408
F4 = {
    "fo": [(754, 1379), (836, 1377), (920, 1375), (996, 1354), (1083, 1290), (1163, 1147), (1244, 996), (1328, 816), (1411, 670), (1491, 536),
           (1574, 403), (1652, 302), (1732, 241), (1817, 195), (1898, 116), (1982, 88), (2065, 83)],
    "Q": [(318, 1382), (404, 1380), (477, 1384), (561, 1370), (641, 1373), (735, 1294), (775, 1272), (809, 1180), (855, 1098), (893, 1107),
          (937, 1045), (977, 922), (1025, 817), (1058, 692), (1102, 555), (1138, 517), (1179, 402), (1218, 208), (1300, 214), (1385, 139),
          (1465, 130), (1546, 117), (1628, 106), (1705, 94), (1793, 94), (1879, 88)],
}


def fig4(image, which):
    d = C.dark_mask(image)
    k = K4
    ax = C.Axes(d, 1385 * k, 262 * k, (int(1050 * k), int(2290 * k)), (int(100 * k), int(1340 * k)),
                [(1330 * k, 0), (1737 * k, 50), (2145 * k, 100)],
                [(74 * k, 1.0), (402 * k, 0.75), (731 * k, 0.5), (1058 * k, 0.25)], y_zero=0.0, reach=(14, 26))
    R, ms = C.markers(d, _px(k, F4[which]), "solid" if which == "fo" else "open", 40, stroke=11, win=16)
    return C.with_bars(d, ax, ms, R, "solid circle (fo)" if which == "fo" else "open circle (Qrel)")


# ---- Fig. 5
KON, KOFF = 2840 / 2016, 2790 / 1999
F5 = {
    ("on", "K"): [(520, 482), (681, 696), (837, 853), (998, 949), (1155, 1055), (1310, 1104), (1469, 1162), (1625, 1227)],
    ("on", "g"): [(635, 634), (790, 746), (950, 912), (1106, 1007), (1260, 1102), (1419, 1194), (1720, 1306)],
    ("off", "K"): [(533, 1247), (693, 1166), (852, 1021), (1010, 939), (1166, 796), (1324, 691), (1481, 652)],
    ("off", "g"): [(645, 1261), (805, 1118), (968, 1007), (1121, 934), (1275, 717), (1429, 667), (1592, 588)],
}


def fig5(image, panel, which):
    d = C.dark_mask(image)
    if panel == "on":
        k = KON
        ax = C.Axes(d, 1631 * k, 368 * k, (int(500 * k), int(1930 * k)), (int(110 * k), int(1600 * k)),
                    [(683 * k, 0), (1079 * k, 25), (1466 * k, 50)], [(73 * k, 1.0), (854 * k, 0.5)], y_zero=0.0)
    else:
        k = KOFF
        ax = C.Axes(d, 1631 * k, 367 * k, (int(500 * k), int(1810 * k)), (int(110 * k), int(1600 * k)),
                    [(530 * k, -100), (930 * k, -75), (1325 * k, -50)], [(57 * k, 1.0), (849 * k, 0.5)], y_zero=0.0)
    R, ms = C.markers(d, _px(k, F5[(panel, which)]), "solid" if which == "K" else "open", 46, stroke=13, win=16)
    return C.points(ax, ms, "solid circle (ionic)" if which == "K" else "open circle (gating)")


# ---- Fig. 6B
K6 = 2950 / 2184
F6 = [(320, 932), (334, 865), (339, 793), (361, 744), (387, 642), (411, 599), (432, 585), (479, 493), (522, 438), (569, 392), (633, 315),
      (747, 243), (866, 221), (1434, 181), (1550, 169), (2005, 156)]


def fig6b(image):
    d = C.dark_mask(image)
    k = K6
    ys = [(164 * k, 600), (618 * k, 400), (1071 * k, 200)]
    span = ((int(400 * k), int(1450 * k)), (int(100 * k), int(1500 * k)))
    left = C.Axes(d, 1529 * k, 296 * k, *span, [(751 * k, 1), (1204 * k, 2)], ys, y_zero=0.0, x_zero=0.0, reach=(6, 12))
    right = C.Axes(d, 1529 * k, 296 * k, *span, [(1549 * k, 5), (2007 * k, 10)], ys, y_zero=0.0, reach=(6, 12))
    R, ms = C.markers(d, _px(k, F6), "solid", 28, win=8)
    a = [m for m in ms if m[0] < 1495 * k]
    b = [m for m in ms if m[0] >= 1495 * k]
    return (C.points(left, a, "solid circle, left of the axis break") + C.points(right, b, "solid circle, right of the axis break"))
