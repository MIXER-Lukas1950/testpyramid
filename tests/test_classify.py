"""Tests for sorting test functions into small, medium, and large sizes."""

from pathlib import Path

from testpyramid.classify import LARGE, MEDIUM, SMALL, classify_source

PATH = Path("test_example.py")


def test_pure_function_test_is_small():
    source = "def test_add():\n    assert 1 + 2 == 3\n"
    [case] = classify_source(source, PATH)
    assert case.size == SMALL


def test_reading_a_file_makes_a_test_medium():
    source = "def test_read():\n    assert open('data.txt').read()\n"
    [case] = classify_source(source, PATH)
    assert case.size == MEDIUM


def test_tmp_path_fixture_makes_a_test_medium():
    source = "def test_write(tmp_path):\n    assert tmp_path\n"
    [case] = classify_source(source, PATH)
    assert case.size == MEDIUM


def test_request_to_localhost_stays_medium():
    source = (
        "import time\n"
        "def test_local():\n"
        "    time.sleep(1)\n"
        "    requests.get('http://localhost:8000/health')\n"
    )
    [case] = classify_source(source, PATH)
    assert case.size == MEDIUM


def test_request_to_remote_host_makes_a_test_large():
    source = "def test_remote():\n    requests.get('https://example.com/api')\n"
    [case] = classify_source(source, PATH)
    assert case.size == LARGE


def test_size_marker_overrides_detected_size():
    source = (
        "import pytest\n"
        "@pytest.mark.small\n"
        "def test_in_memory_file(tmp_path):\n"
        "    assert tmp_path\n"
    )
    [case] = classify_source(source, PATH)
    assert case.size == SMALL


def test_sleep_calls_are_counted():
    source = "import time\ndef test_wait():\n    time.sleep(1)\n    time.sleep(2)\n"
    [case] = classify_source(source, PATH)
    assert case.sleeps == 2


def test_loops_in_a_test_are_reported():
    source = "def test_loop():\n    for n in range(3):\n        assert n >= 0\n"
    [case] = classify_source(source, PATH)
    assert case.logic == ["for on line 2"]


def test_helper_functions_are_not_counted_as_tests():
    source = (
        "def helper():\n    return 1\ndef test_uses_helper():\n    assert helper()\n"
    )
    cases = classify_source(source, PATH)
    assert [case.name for case in cases] == ["test_uses_helper"]
