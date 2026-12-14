# SPDX-License-Identifier: MIT
"""Run the three published checks and compare them with REPRODUCTION.txt."""

import argparse
import hashlib
import json
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys


ROOT = Path(__file__).resolve().parent
PROGRAMS = (
    "verify_composite_beacon.py",
    "verify_early_finish_20261126.py",
    "verify_face_flash_20261127.py",
)
PYTHON_VERSION = "3.14.4"
SOLVER_BANNERS = {
    "z3": r"^Z3 version 4\.13\.3(?:\s|$)",
    "cvc5": r"^(?:This is )?cvc5 (?:version )?1\.4\.2 \[git 282d5e0(?:\s|\])",
}
RECORDED_RUN = re.compile(
    r"^\$ python3 -B (?P<name>\S+)[^\n]*\n"
    r"SHA256 (?P<sha>[0-9a-f]{64})\n(?P<stdout>.*?)^Exit (?P<rc>\d+)$",
    re.MULTILINE | re.DOTALL,
)


class ReproductionError(Exception):
    """The environment, result or recorded evidence differs from the release."""


def load_input(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or set(data) != set(SOLVER_BANNERS):
        raise ValueError("expected exactly the keys z3 and cvc5")
    for name, executable in data.items():
        if not isinstance(executable, str) or not executable.strip():
            raise ValueError(f"{name} must be a nonempty executable name or path")
        if executable != executable.strip() or any(char in executable for char in "\0\r\n"):
            raise ValueError(f"{name} contains invalid whitespace or control characters")
    return data


def resolve_solvers(selectors):
    solvers = {}
    banners = []
    for name, pattern in SOLVER_BANNERS.items():
        executable = shutil.which(selectors[name])
        if executable is None:
            raise ReproductionError(f"{name} executable not found: {selectors[name]}")
        executable = str(Path(executable).absolute())
        completed = subprocess.run(
            [executable, "--version"], capture_output=True, timeout=30, check=False
        )
        banner, _, _ = completed.stdout.decode("utf-8").partition("\n")
        banner = banner.strip()
        if completed.returncode != 0 or re.match(pattern, banner) is None:
            raise ReproductionError(f"{name} did not report the recorded version: {banner!r}")
        banners.append(f"{name} version: {banner}")
        solvers[name] = executable
    return solvers, banners


def reproduce(selectors):
    python_version = platform.python_version()
    if python_version != PYTHON_VERSION:
        raise ReproductionError(f"expected Python {PYTHON_VERSION}, got {python_version}")

    recording = (ROOT / "REPRODUCTION.txt").read_text(encoding="utf-8")
    runs = list(RECORDED_RUN.finditer(recording))
    if tuple(run["name"] for run in runs) != PROGRAMS:
        raise ReproductionError("REPRODUCTION.txt must record each of the three runs in order")

    solvers, banners = resolve_solvers(selectors)
    result = [
        "Dynamic Perception and Identity Preservation: reproduced results",
        f"Python {python_version}",
        *banners,
    ]
    for run in runs:
        name = run["name"]
        source = (ROOT / name).read_bytes()
        digest = hashlib.sha256(source).hexdigest()
        if digest != run["sha"]:
            raise ReproductionError(f"{name}: SHA256 differs from REPRODUCTION.txt")
        command = [sys.executable, "-B", "-"]
        if name == "verify_face_flash_20261127.py":
            command.extend(["--z3", solvers["z3"], "--cvc5", solvers["cvc5"]])
        completed = subprocess.run(
            command, input=source, cwd=ROOT, capture_output=True, timeout=600, check=False
        )
        stdout = completed.stdout.decode("utf-8").replace("\r\n", "\n")
        if completed.returncode != 0 or run["rc"] != "0":
            raise ReproductionError(
                f"{name}: exit {completed.returncode}, recorded {run['rc']}; "
                f"{completed.stderr.decode('utf-8', errors='replace').strip()}"
            )
        if stdout != run["stdout"]:
            raise ReproductionError(f"{name}: stdout differs from REPRODUCTION.txt")
        result.extend(["", f"Program {name}", f"SHA256 {digest}", stdout[:-1], "Exit 0"])

    payload = ("\n".join(result) + "\n").encode("utf-8")
    output = Path.cwd() / "reproduced.txt"
    try:
        with output.open("xb") as handle:
            handle.write(payload)
    except FileExistsError:
        if output.is_symlink() or output.read_bytes() != payload:
            raise ReproductionError("existing reproduced.txt differs; use a fresh directory")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True, help="JSON with solver executable selectors")
    args = parser.parse_args()
    try:
        selectors = load_input(args.input)
    except (OSError, ValueError) as error:
        print(f"INPUT_ERROR: {error}", file=sys.stderr)
        return 2
    try:
        reproduce(selectors)
    except (OSError, ValueError, ReproductionError, subprocess.TimeoutExpired) as error:
        print(f"REPRODUCTION_ERROR: {error}", file=sys.stderr)
        return 1
    print("All three executions match REPRODUCTION.txt. Results are in reproduced.txt.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
