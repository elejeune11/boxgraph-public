def read(image, at):
    h, w = image.shape[:2]
    return [{"x": 1.0, "y": 0.0, "lo": -1.0, "hi": 1.0, "px": [w / 2, h / 2], "note": f"probe {w}x{h}"}]
