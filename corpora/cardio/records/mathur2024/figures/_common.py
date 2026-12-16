"""Shared helpers for the figure readings of mathur2024. Nothing here holds a value from the paper."""

import numpy as np


def groups(idx, gap=1):
    """Split sorted integer indices into runs of consecutive values (gaps up to `gap` bridged)."""
    out, cur = [], []
    for i in idx:
        if cur and i - cur[-1] > gap:
            out.append(cur)
            cur = []
        cur.append(int(i))
    if cur:
        out.append(cur)
    return out


def centers(idx, gap=1):
    return [float(np.mean(g)) for g in groups(idx, gap)]


def fit(pixels, labels):
    """Straight-line fit value = a + b * pixel; returns (a, b, largest misfit in pixels)."""
    p = np.asarray(pixels, float)
    v = np.asarray(labels, float)
    b, a = np.polyfit(p, v, 1)
    mis = float(np.max(np.abs((v - a) / b - p)))
    return float(a), float(b), mis


def dark(img, level=110):
    rgb = img[..., :3].astype(int)
    return (rgb[..., 0] < level) & (rgb[..., 1] < level) & (rgb[..., 2] < level)


def load(name):
    import importlib.util
    from pathlib import Path

    spec = importlib.util.spec_from_file_location("mathur2024_" + name, Path(__file__).with_name(name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod
