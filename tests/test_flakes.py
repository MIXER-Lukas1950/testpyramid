"""Tests for the flaky test cost estimate from Chapter 11."""

from testpyramid.flakes import FlakeEstimate, verdict


def test_chapter_example_gives_ten_flakes_per_day():
    estimate = FlakeEstimate(
        tests=10_000, rate=0.001, runs_per_day=1, minutes_per_flake=30
    )
    assert round(estimate.flakes_per_day, 6) == 10.0


def test_hours_lost_uses_minutes_per_flake():
    estimate = FlakeEstimate(
        tests=10_000, rate=0.001, runs_per_day=1, minutes_per_flake=30
    )
    assert round(estimate.hours_lost_per_day, 6) == 5.0


def test_one_flaky_test_in_one_test_suite_always_flakes():
    estimate = FlakeEstimate(tests=1, rate=1.0, runs_per_day=1, minutes_per_flake=1)
    assert estimate.chance_run_flakes == 1.0


def test_one_percent_rate_gets_a_warning():
    assert "ignore failures" in verdict(0.01)


def test_googles_rate_is_acceptable():
    assert verdict(0.0015) == "At or below Google's 0.15% rate."
