# testpyramid

`testpyramid` is a small command-line tool that checks a pytest suite against
the ideas in Chapter 11, ["Testing
Overview"](https://abseil.io/resources/swe-book/html/ch11.html), of *Software
Engineering at Google*. It reads your test files without running them, sorts
every test into one of Google's three **test sizes**, and tells you whether
your suite is shaped like a healthy **test pyramid**, an **ice cream cone**, or
an **hourglass**. It can also estimate how much time **flaky tests** cost a
team.

## Why test size matters

Google classifies tests by the resources they use instead of by how many lines
they have:

| Size | Where it runs | What it may do |
|---|---|---|
| small | one process | no sleeping, no disk, no network |
| medium | one machine | other processes, threads, disk, network on localhost |
| large | anywhere | network calls to other machines |

Small tests are fast and deterministic, so Google aims for a mix of roughly
80% small (unit) tests, 15% medium (integration) tests, and 5% large
(end-to-end) tests.

## Installation

The tool uses only the Python standard library. With
[uv](https://docs.astral.sh/uv/) installed, clone the repository and run:

```bash
uv sync
```

## Usage

### Scan a test suite

```bash
uv run testpyramid scan path/to/tests
```

Add `--verbose` to see why each test received its size. The tool treats a test
as:

- **large** when it calls `requests.get`, `urlopen`, or a similar function with
  a URL that is not `localhost`
- **medium** when it opens files, uses the `tmp_path` fixture, sleeps, starts a
  subprocess or thread, or opens a socket
- **small** otherwise

A `@pytest.mark.small`, `@pytest.mark.medium`, or `@pytest.mark.large` marker
overrides the detected size, which is useful for a test that uses an in-memory
file system. The scan also lists tests that call `sleep()` and tests that
contain loops or conditionals, since the chapter says a test should be "obvious
upon inspection."

Try it on the included example, which is shaped like an ice cream cone:

```bash
uv run testpyramid scan examples/ice_cream_cone
```

### Estimate the cost of flaky tests

```bash
uv run testpyramid flakes --tests 10000 --rate 0.1
```

The `--rate` option is the chance, in percent, that one test fails when it
should pass. With the defaults, the tool reproduces the chapter's example:
10,000 tests with a 0.1% flaky rate cause about 10 flakes every day. Use
`--runs` for the number of suite runs per day and `--minutes` for how long one
investigation takes.

## Limitations

The scan is a heuristic based on the names of the functions a test calls. It
cannot see inside helper functions or fixtures, and a method named `run` or
`get` might not really start a process or use the network. Treat the output as
a starting point for a conversation about your suite, not as a final grade.

## Development

```bash
uv run pytest
uv run ruff check .
uv run ruff format --check .
```
