"""Hodgkin's class of excitability from a model that can be run at any current
(`corpora/action_potential/shared/excitability.py`), checked on neurons whose firing rate is given by a formula."""

import importlib.util
import math
import sys
from pathlib import Path

import pytest

SHARED = Path(__file__).parents[1] / "corpora" / "action_potential" / "shared"


@pytest.fixture(scope="module")
def S():
    sys.path.insert(0, str(SHARED))  # as the runner does: the shared modules import each other by name
    try:
        spec = importlib.util.spec_from_file_location("excitability", SHARED / "excitability.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    finally:
        sys.path.remove(str(SHARED))
    return mod


def _neuron(rate_of, duration, calls=None):
    """A neuron that fires regularly at rate_of(I) for the whole step (0 or None: silent; 'one': one spike)."""
    def fire(i):
        if calls is not None:
            calls.append(i)
        r = rate_of(i)
        if r == "one":
            return [1.0]
        if r == "damped":
            return [1.0, 11.0, 22.0]
        if not r:
            return []
        return [k / r for k in range(1, int(duration * r) + 1)]
    return fire


def test_sustained_firing_lasts_to_the_end_of_the_step(S):
    """A damped train, or fewer than four spikes, is not sustained firing; a train that lasts to the end is."""
    assert not S.sustained([1, 11, 22], 1000.0)
    assert not S.sustained([1, 11, 21, 31, 41], 1000.0)  # dies out early
    assert S.sustained([200, 400, 600, 800], 1000.0)
    assert not S.sustained([], 1000.0)


def test_excitability_sweep_does_not_depend_on_the_grid(S):
    """The class, the onset and the rate at the onset are the same from a coarse and a fine grid."""
    def f(i):
        return 0.05 * (i - 2.0) ** 0.5 if i > 2.0 else 0
    out = [S.excitability_sweep(_neuron(f, 5000.0), grid, 5000.0)
           for grid in ([0, 1, 5, 10], [0.5 * k for k in range(21)], [0, 1.9, 9.9])]
    assert [o["class"] for o in out] == ["class 1"] * 3
    assert max(o["onset_current"] for o in out) - min(o["onset_current"] for o in out) < 0.02


def test_excitability_sweep_sees_the_one_spike_range(S):
    """A membrane with one spike, then a damped train, then sustained firing is class 2, and the ratio of the two
    thresholds is given."""
    def f(i):
        return 0 if i < 2 else "one" if i < 4 else "damped" if i < 6 else 0.05 + 0.002 * (i - 6)
    o = S.excitability_sweep(_neuron(f, 1000.0), [0, 1, 3, 5, 10, 20], 1000.0)
    assert o["class"] == "class 2"
    assert abs(o["rheobase"] - 2) < 0.01 and abs(o["onset_current"] - 6) < 0.02
    assert abs(o["onset_over_rheobase"] - 3) < 0.02


def test_excitability_sweep_class_3_needs_a_range_past_rheobase(S):
    """No sustained firing is class 3 only when the sweep reaches 2.5 times the rheobase; short of it, no label."""
    f = _neuron(lambda i: "one" if i >= 2 else 0, 1000.0)
    assert S.excitability_sweep(f, [0, 1, 3, 6], 1000.0)["class"] == "class 3"
    o = S.excitability_sweep(f, [0, 1, 3, 4], 1000.0)
    assert o["class"] is None and "2.5" in o["why"]


def test_excitability_sweep_gives_no_label_where_it_cannot_decide(S):
    """No spike, firing at the lowest current, a sweep that stops too near the onset, and a step too short to show
    a low rate all give no label, and say why."""
    assert S.excitability_sweep(_neuron(lambda i: 0, 1000.0), [0, 1, 2], 1000.0)["class"] is None
    o = S.excitability_sweep(_neuron(lambda i: 0.05, 1000.0), [0, 1, 2], 1000.0)
    assert o["class"] is None and "lowest current" in o["why"]
    o = S.excitability_sweep(_neuron(lambda i: 0.05 if i > 2 else 0, 1000.0), [0, 1, 3], 1000.0)
    assert o["class"] is None and "2.5" in o["why"]
    o = S.excitability_sweep(_neuron(lambda i: 0.05 * (i - 2.0) ** 0.5 if i > 2 else 0, 80.0), [0, 1, 10], 80.0)
    assert o["class"] is None and "too short" in o["why"]


def test_excitability_sweep_with_a_threshold_at_or_below_zero_current(S):
    """Where the onset is not a positive current, a multiple of it means nothing: the whole sweep gives the top rate."""
    o = S.excitability_sweep(_neuron(lambda i: 0.05 + 0.001 * (i + 8) if i > -8 else 0, 1000.0), [-12, -10, -4], 1000.0)
    assert o["class"] == "class 2" and o["top_current"] == -4


def test_a_rate_that_falls_slowly_to_zero_may_get_no_label(S):
    """Where the interval grows only as the logarithm of the distance from the onset, the rate seen is still a fair part of
    the top rate; the rule gives no label rather than class 2."""
    def f(i):
        return 1.0 / (15.0 + 10.0 * math.log(1 + 4.0 / (i - 2.0))) if i > 2.0 else 0
    o = S.excitability_sweep(_neuron(f, 5000.0), [0, 1, 5, 10], 5000.0)
    assert o["class"] is None and "between" in o["why"]
