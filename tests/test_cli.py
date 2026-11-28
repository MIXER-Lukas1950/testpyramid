"""Tests for the testpyramid command-line interface."""

from testpyramid.cli import main


def test_scan_prints_the_suite_shape(tmp_path, capsys):
    (tmp_path / "test_math.py").write_text("def test_add():\n    assert 1 + 1 == 2\n")
    main(["scan", str(tmp_path)])
    assert "Shape: pyramid" in capsys.readouterr().out


def test_scan_of_missing_path_returns_error_code(tmp_path):
    assert main(["scan", str(tmp_path / "missing")]) == 2


def test_flakes_uses_chapter_example_by_default(capsys):
    main(["flakes"])
    assert "Expected flakes/day:  10.0" in capsys.readouterr().out
