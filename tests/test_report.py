"""Tests for naming the shape of a suite's test pyramid."""

from pathlib import Path

from testpyramid.classify import LARGE, MEDIUM, SMALL, ClassifiedTest
from testpyramid.report import (
    EMPTY,
    HOURGLASS,
    ICE_CREAM_CONE,
    PYRAMID,
    render,
    shape,
    summarize,
)


def make_cases(small: int, medium: int, large: int) -> list[ClassifiedTest]:
    sizes = [SMALL] * small + [MEDIUM] * medium + [LARGE] * large
    return [
        ClassifiedTest(name=f"test_{n}", path=Path("test_x.py"), line=n, size=size)
        for n, size in enumerate(sizes)
    ]


def test_googles_target_mix_is_a_pyramid():
    assert shape(summarize(make_cases(80, 15, 5))) == PYRAMID


def test_more_large_than_small_tests_is_an_ice_cream_cone():
    assert shape(summarize(make_cases(2, 3, 10))) == ICE_CREAM_CONE


def test_few_medium_tests_between_small_and_large_is_an_hourglass():
    assert shape(summarize(make_cases(40, 2, 30))) == HOURGLASS


def test_suite_with_no_tests_is_empty():
    assert shape(summarize([])) == EMPTY


def test_summary_reports_percent_of_each_size():
    summary = summarize(make_cases(3, 1, 0))
    assert summary.percent(SMALL) == 75.0


def test_report_lists_tests_that_sleep():
    cases = make_cases(1, 0, 0)
    cases[0].sleeps = 1
    assert "test_0" in render(cases).split("call sleep()")[1]
