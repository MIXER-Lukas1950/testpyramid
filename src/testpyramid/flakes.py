"""Estimate the cost of flaky tests with the math from Chapter 11.

The chapter's case study says that if each of 10,000 daily test runs has a
0.1% chance of failing when it should pass, a team investigates about 10
flakes per day. It also says tests begin to lose value as flakiness nears 1%.
"""

from dataclasses import dataclass

# Google reports a flaky rate of about 0.15%, and value drops near 1%
GOOGLE_RATE = 0.0015
DANGER_RATE = 0.01


@dataclass
class FlakeEstimate:
    """The expected cost of flakiness for one suite."""

    tests: int
    rate: float
    runs_per_day: int
    minutes_per_flake: float

    @property
    def flakes_per_day(self) -> float:
        """Expected number of flaky failures across one day of runs."""
        return self.tests * self.rate * self.runs_per_day

    @property
    def chance_run_flakes(self) -> float:
        """Chance that one full run of the suite has at least one flake."""
        return 1 - (1 - self.rate) ** self.tests

    @property
    def hours_lost_per_day(self) -> float:
        """Engineer hours spent each day investigating flakes."""
        return self.flakes_per_day * self.minutes_per_flake / 60


def verdict(rate: float) -> str:
    """Compare a flaky rate with Google's rate and with the 1% danger line."""
    if rate >= DANGER_RATE:
        return "At or above 1%: engineers will start to ignore failures."
    if rate > GOOGLE_RATE:
        return "Above Google's 0.15% rate: invest time in fixing flakes."
    return "At or below Google's 0.15% rate."


def render(estimate: FlakeEstimate) -> str:
    """Build the text report that the flakes command prints."""
    return "\n".join(
        [
            f"Tests per run:        {estimate.tests:,}",
            f"Flaky rate per test:  {estimate.rate:.2%}",
            f"Runs per day:         {estimate.runs_per_day:,}",
            "",
            f"Expected flakes/day:  {estimate.flakes_per_day:,.1f}",
            f"Chance a run flakes:  {estimate.chance_run_flakes:.3%}",
            (
                f"Hours lost per day:   {estimate.hours_lost_per_day:,.1f}"
                f" (at {estimate.minutes_per_flake:g} minutes per investigation)"
            ),
            "",
            verdict(estimate.rate),
        ]
    )
