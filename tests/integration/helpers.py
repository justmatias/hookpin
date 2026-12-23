import subprocess
import sys
from pathlib import Path

from hookpin.cli import main


def run_hookpin(*configs: Path | str, lockfile: Path, extra: list[str] | None = None) -> int:
    argv: list[str] = []
    for config in configs:
        argv += ["--config", str(config)]
    argv += ["--lockfile", str(lockfile)]
    if extra:
        argv += extra
    return main(argv)


def run_hookpin_process(
    config: Path, *, lockfile: Path, environment: dict[str, str]
) -> subprocess.CompletedProcess[bytes]:
    command = [sys.executable, "-m", "hookpin", "--config", str(config)]
    command += ["--lockfile", str(lockfile)]
    return subprocess.run(command, env=environment, capture_output=True, check=False)
