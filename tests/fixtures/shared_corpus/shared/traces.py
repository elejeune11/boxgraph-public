"""Shared processing code of a test corpus: one definition every record's models use."""


def time_average(x, y):
    """The trapezoidal time average of a trace."""
    area = sum((x[i + 1] - x[i]) * (y[i + 1] + y[i]) / 2 for i in range(len(x) - 1))
    return area / (x[-1] - x[0])
