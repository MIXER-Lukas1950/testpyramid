"""Classify pytest test functions into Google's small, medium, and large sizes.

Chapter 11 of Software Engineering at Google defines a test's size by the
resources it uses, not by how many lines it has:

- small tests run in a single process and make no blocking calls, so they
  cannot sleep, touch the disk, or use the network
- medium tests run on a single machine, so they may use other processes,
  threads, the disk, and the network on localhost only
- large tests may reach other machines over the network

This module reads test files with the ast module, without running them, and
looks for calls that show which resources each test needs.
"""

import ast
from dataclasses import dataclass, field
from pathlib import Path

SMALL = "small"
MEDIUM = "medium"
LARGE = "large"
SIZES = (SMALL, MEDIUM, LARGE)

# Calls that need more than a single process or that block, so a test that
# makes one of them is at least medium-sized
MEDIUM_CALLS = {
    "open",
    "read_text",
    "write_text",
    "read_bytes",
    "write_bytes",
    "mkdir",
    "unlink",
    "sleep",
    "run",
    "Popen",
    "check_output",
    "check_call",
    "Thread",
    "Process",
    "Pool",
    "socket",
    "connect",
}

# Pytest fixtures that give a test access to the disk or to other processes
MEDIUM_FIXTURES = {"tmp_path", "tmpdir", "tmp_path_factory", "capfd"}

# Calls that open a connection to some other machine when given a remote URL
NETWORK_CALLS = {
    "get",
    "post",
    "put",
    "delete",
    "request",
    "urlopen",
    "create_connection",
    "connect",
}

LOCAL_HOSTS = ("localhost", "127.0.0.1", "[::1]", "0.0.0.0")

# Chapter 11 discourages conditionals and loops in tests
CONTROL_FLOW = (ast.If, ast.For, ast.While)


@dataclass
class ClassifiedTest:
    """One test function and the evidence used to give it a size."""

    name: str
    path: Path
    line: int
    size: str
    reasons: list[str] = field(default_factory=list)
    sleeps: int = 0
    logic: list[str] = field(default_factory=list)


def call_name(node: ast.Call) -> str:
    """Return the final name of a call, such as sleep for time.sleep()."""
    func = node.func
    if isinstance(func, ast.Attribute):
        return func.attr
    if isinstance(func, ast.Name):
        return func.id
    return ""


def remote_urls(node: ast.Call) -> list[str]:
    """Return the URL strings in a call's arguments that name another machine."""
    urls = []
    for arg in list(node.args) + [keyword.value for keyword in node.keywords]:
        if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
            text = arg.value
            if text.startswith(("http://", "https://")) and not any(
                host in text for host in LOCAL_HOSTS
            ):
                urls.append(text)
    return urls


def size_marker(function: ast.FunctionDef) -> str | None:
    """Return the size from a @pytest.mark.small/medium/large decorator, if any."""
    for decorator in function.decorator_list:
        target = decorator.func if isinstance(decorator, ast.Call) else decorator
        if isinstance(target, ast.Attribute) and target.attr in SIZES:
            return target.attr
    return None


def classify_function(function: ast.FunctionDef, path: Path) -> ClassifiedTest:
    """Give one test function a size and record why it got that size."""
    case = ClassifiedTest(
        name=function.name, path=path, line=function.lineno, size=SMALL
    )
    fixtures = {argument.arg for argument in function.args.args}
    for fixture in sorted(fixtures & MEDIUM_FIXTURES):
        case.reasons.append(f"uses the {fixture} fixture")
    for node in ast.walk(function):
        if isinstance(node, CONTROL_FLOW):
            kind = type(node).__name__.lower()
            case.logic.append(f"{kind} on line {node.lineno}")
        if not isinstance(node, ast.Call):
            continue
        name = call_name(node)
        urls = remote_urls(node) if name in NETWORK_CALLS else []
        if urls:
            case.reasons.append(f"line {node.lineno}: calls {name}() on {urls[0]}")
            case.size = LARGE
        elif name in MEDIUM_CALLS:
            case.reasons.append(f"line {node.lineno}: calls {name}()")
        if name == "sleep":
            case.sleeps += 1
    if case.size != LARGE and case.reasons:
        case.size = MEDIUM
    marker = size_marker(function)
    if marker is not None:
        case.reasons.insert(0, f"marked @pytest.mark.{marker}")
        case.size = marker
    return case


def classify_source(source: str, path: Path) -> list[ClassifiedTest]:
    """Classify every test function in one file's source code."""
    tree = ast.parse(source, filename=str(path))
    cases = []
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name.startswith("test"):
            cases.append(classify_function(node, path))
    return sorted(cases, key=lambda case: case.line)


def find_test_files(root: Path) -> list[Path]:
    """Find pytest files (test_*.py and *_test.py) under a file or directory."""
    if root.is_file():
        return [root]
    files = set(root.rglob("test_*.py")) | set(root.rglob("*_test.py"))
    skipped = {".venv", "venv", ".git", "node_modules", "__pycache__"}
    return sorted(path for path in files if not skipped.intersection(path.parts))


def classify_path(root: Path) -> list[ClassifiedTest]:
    """Classify every test function found under a file or directory."""
    cases = []
    for path in find_test_files(root):
        source = path.read_text(encoding="utf-8")
        cases.extend(classify_source(source, path))
    return cases
