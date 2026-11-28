"""Summarize a classified test suite and name the shape of its pyramid.

Chapter 11 of Software Engineering at Google says Google aims for roughly 80%
narrow unit tests, 15% integration tests, and 5% end-to-end tests. It also
names two shapes to avoid:

- the ice cream cone, with many large tests and few small ones
- the hourglass, with many small and large tests but few medium ones
"""

from dataclasses import dataclass

from testpyramid.classify import LARGE, MEDIUM, SIZES, SMALL, ClassifiedTest

# Google's rough target mix from Figure 11-3, as percentages
TARGET = {SMALL: 80.0, MEDIUM: 15.0, LARGE: 5.0}

PYRAMID = "pyramid"
ICE_CREAM_CONE = "ice cream cone"
HOURGLASS = "hourglass"
UNEVEN = "uneven"
EMPTY = "empty"


@dataclass
class Summary:
    """Counts and percentages of each test size in a suite."""

    counts: dict[str, int]
    total: int

    def percent(self, size: str) -> float:
        """Return the share of the suite that has the given size."""
        if self.total == 0:
            return 0.0
        return 100.0 * self.counts[size] / self.total


def summarize(cases: list[ClassifiedTest]) -> Summary:
    """Count how many tests have each size."""
    counts = {size: 0 for size in SIZES}
    for case in cases:
        counts[case.size] += 1
    return Summary(counts=counts, total=len(cases))


def shape(summary: Summary) -> str:
    """Name the shape of a suite's test pyramid."""
    small = summary.counts[SMALL]
    medium = summary.counts[MEDIUM]
    large = summary.counts[LARGE]
    if summary.total == 0:
        return EMPTY
    if large > small:
        return ICE_CREAM_CONE
    if large > 0 and medium < large and medium < small:
        return HOURGLASS
    if small >= medium >= large:
        return PYRAMID
    return UNEVEN


ADVICE = {
    PYRAMID: "Most tests are small, so the suite should stay fast and stable.",
    ICE_CREAM_CONE: (
        "There are more large tests than small ones. Expect a slow, flaky suite "
        "and move logic checks into small unit tests."
    ),
    HOURGLASS: (
        "There are few medium tests between the small and large ones. Add "
        "integration tests so that failures show up before end-to-end runs."
    ),
    UNEVEN: (
        "Medium tests outnumber small ones. Look for tests that touch the disk "
        "or other processes and give them test doubles."
    ),
    EMPTY: "No test functions were found.",
}


def bar(percent: float, width: int = 30) -> str:
    """Draw a text bar whose length matches a percentage."""
    filled = round(width * percent / 100)
    return "#" * filled + "." * (width - filled)


def render(cases: list[ClassifiedTest], verbose: bool = False) -> str:
    """Build the text report that the scan command prints."""
    summary = summarize(cases)
    lines = [f"Found {summary.total} test functions", ""]
    lines.append(f"{'size':<8}{'count':>6}{'share':>8}{'target':>8}  bar")
    for size in reversed(SIZES):
        share = summary.percent(size)
        lines.append(
            f"{size:<8}{summary.counts[size]:>6}{share:>7.1f}%"
            f"{TARGET[size]:>7.0f}%  {bar(share)}"
        )
    suite_shape = shape(summary)
    lines += ["", f"Shape: {suite_shape}", ADVICE[suite_shape]]
    sleepers = [case for case in cases if case.sleeps]
    if sleepers:
        lines += ["", "Tests that call sleep() (slow and a common source of flakes):"]
        lines += [f"  {case.path}:{case.line} {case.name}" for case in sleepers]
    with_logic = [case for case in cases if case.logic]
    if with_logic:
        lines += ["", "Tests with loops or conditionals (a test should be obvious):"]
        lines += [
            f"  {case.path}:{case.line} {case.name} ({', '.join(case.logic)})"
            for case in with_logic
        ]
    if verbose:
        lines += ["", "Every test:"]
        for case in cases:
            why = "; ".join(case.reasons) or "single process, no blocking calls"
            lines.append(f"  [{case.size}] {case.path}:{case.line} {case.name}: {why}")
    return "\n".join(lines)
