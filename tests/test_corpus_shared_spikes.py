"""The action potential corpus's shared spike features (`corpora/action_potential/shared/spikes.py`),
checked on synthetic traces whose answers are known exactly."""

import importlib.util
import math
from pathlib import Path

import pytest

LIB = Path(__file__).parents[1] / "corpora" / "action_potential" / "shared" / "spikes.py"


@pytest.fixture(scope="module")
def S():
    spec = importlib.util.spec_from_file_location("spikes", LIB)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _train(times, dt=0.01, t_end=100.0, rest=-65.0, peak=30.0, half=0.5):
    """A trace at `rest` with a triangular spike of half-width `half` centred on each time."""
    t = [i * dt for i in range(int(t_end / dt) + 1)]
    v = []
    for x in t:
        y = rest
        for s in times:
            d = abs(x - s)
            if d < 2 * half:
                y = max(y, peak - (peak - rest) * d / (2 * half))
        v.append(y)
    return t, v


def test_spikes_are_found_at_their_threshold_crossings(S):
    """Each spike is found once, at its upward crossing of the threshold, and nothing between spikes."""
    t, v = _train([10, 30, 55])
    times = S.spike_times(t, v, threshold=0.0)
    assert len(times) == 3
    up = 30 / 95  # the rise is linear from -65 to 30 over one ms, so 0 mV is reached 30/95 ms before the peak
    for got, want in zip(times, [10 - up, 30 - up, 55 - up]):
        assert math.isclose(got, want, abs_tol=0.011)


def test_a_flipped_convention_finds_the_same_spikes(S):
    """A trace in Hodgkin and Huxley's convention (depolarization negative) gives the same spikes with polarity -1."""
    t, v = _train([10, 30])
    assert S.spike_peaks(t, [-x for x in v], threshold=0.0, polarity=-1) == S.spike_peaks(t, v, threshold=0.0)


def test_rates_intervals_and_adaptation(S):
    """Rate, steady rate, first rate and adaptation index follow their definitions."""
    times = [10.0, 20.0, 32.0, 46.0]
    assert S.interspike_intervals(times) == [10.0, 12.0, 14.0]
    assert math.isclose(S.firing_rate(times, 0.0, 100.0), 0.04)
    assert math.isclose(S.steady_rate(times), 1 / 13)
    assert math.isclose(S.first_rate(times), 0.1)
    assert math.isclose(S.adaptation_index(times), ((2 / 22) + (2 / 26)) / 2)
    assert S.adaptation_index([10.0, 20.0]) is None


def test_spike_shape_gives_threshold_peak_width_and_trough(S):
    """A triangular spike's peak, half-height width and trough are recovered; its threshold is where the upstroke starts."""
    t, v = _train([20], half=0.5)
    (sh,) = S.spike_shapes(t, v)
    assert math.isclose(sh["v_peak"], 30.0, abs_tol=1e-9) and math.isclose(sh["t_peak"], 20.0, abs_tol=1e-9)
    assert math.isclose(sh["v_threshold"], -65.0, abs_tol=1e-9)
    assert math.isclose(sh["width"], 1.0, abs_tol=0.02)  # halfway from -65 to 30, on a rise and fall of 1 ms each
    assert math.isclose(sh["v_trough"], -65.0, abs_tol=1e-9)


def test_fi_features(S):
    """Rheobase is the smallest current with a spike; the f-I slope is fitted over repetitive firing."""
    currents = [0, 1, 2, 3, 4]
    assert S.rheobase(currents, [0, 0, 1, 5, 8]) == 2
    assert math.isclose(S.fi_slope(currents, [None, None, 10.0, 20.0, 30.0]), 10.0)


def test_excitability_class_by_hodgkins_definitions(S):
    """Low onset rate is class 1, high onset rate class 2, no repetitive firing class 3, and in between no label."""
    cur = [1, 2, 3, 4, 5]
    assert S.excitability_class(cur, [0, 3, 6, 9, 12], [None, 2.0, 20.0, 40.0, 60.0]) == "class 1"
    assert S.excitability_class(cur, [0, 3, 6, 9, 12], [None, 40.0, 50.0, 55.0, 60.0]) == "class 2"
    assert S.excitability_class(cur, [0, 1, 1, 1, 1], [None] * 5) == "class 3"
    assert S.excitability_class(cur, [0, 3, 6, 9, 12], [None, 12.0, 30.0, 45.0, 60.0]) is None
    assert S.excitability_class(cur, [0] * 5, [None] * 5) is None
