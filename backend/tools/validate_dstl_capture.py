"""Run Dstl's pinned per-message validator against a local simulator NDJSON export.

Usage from the repository root (Python 3.11+, Git and the .NET 8 SDK):
    python backend/tools/validate_dstl_capture.py capture.ndjson --harness path/to/checkout

Use a local clone of https://github.com/dstl/BSI-Flex-335-v2-Test-Harness.
The runner exports the exact validator and protobuf sources from Git into a
temporary directory and compiles them with their upstream dependency versions.
Building it may restore packages from NuGet. Validation reads only the capture
and does not start the harness services or exercise session behaviour.
The JSON report goes to stdout, build diagnostics to stderr. Exit codes are
0 for every message passed, 1 for an invalid or empty capture, 2 for tool failure.
"""

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile


REVISION = "6a2999d70d761d224914ddd8fa3f663af5005be0"
SOURCES = ("SapientServices/Data/Validation", "SapientServices/sapient_msg")
TOOLS = Path(__file__).resolve().parent


def build_validator(harness: Path, work: Path) -> Path:
    """Build the pinned Dstl sources once for one or more offline checks."""
    archive = work / "source.zip"
    subprocess.run(
        ["git", "-C", str(harness), "archive", "--format=zip", "-o", str(archive), REVISION, *SOURCES],
        check=True,
    )
    with ZipFile(archive) as source:
        source.extractall(work)
    runner = work / "SapientServices"
    for name in ("dstl-capture.cs", "dstl-capture.csproj"):
        shutil.copyfile(TOOLS / name, runner / name)

    subprocess.run(
        ["dotnet", "build", "dstl-capture.csproj", "--nologo", "--verbosity", "quiet"],
        cwd=runner, check=True, stdout=sys.stderr,
    )
    return runner / "bin/Debug/net8.0/dstl-capture.dll"


def run_validator(assembly: Path, capture: Path, *, stdout=None):
    return subprocess.run(
        ["dotnet", str(assembly.resolve()), str(capture.resolve()), REVISION],
        cwd=assembly.parent, stdout=stdout, text=True, encoding="utf-8",
    )


def validate(capture: Path, harness: Path, work: Path) -> int:
    if not capture.is_file():
        raise FileNotFoundError(f"Capture does not exist or is not a file: {capture}")
    assembly = build_validator(harness, work)
    code = run_validator(assembly, capture).returncode
    return code if code in (0, 1) else 2


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("capture", type=Path)
    parser.add_argument("--harness", required=True, type=Path, help="local Dstl harness Git checkout")
    args = parser.parse_args()
    try:
        with tempfile.TemporaryDirectory(prefix="dstl-capture-") as work:
            return validate(args.capture, args.harness, Path(work))
    except (OSError, subprocess.CalledProcessError) as error:
        print(f"Dstl capture check failed: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
