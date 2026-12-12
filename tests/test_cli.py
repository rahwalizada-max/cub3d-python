import subprocess
import sys


def test_missing_argument() -> None:
    result = subprocess.run(
        [sys.executable, "main.py"],
        check=False,
        capture_output=True,
        timeout=10,
    )
    assert result.returncode == 2


def test_missing_map() -> None:
    result = subprocess.run(
        [sys.executable, "main.py", "maps/missing.cub"],
        check=False,
        capture_output=True,
        timeout=10,
    )
    assert result.returncode == 1
    assert b"Error" in result.stderr
