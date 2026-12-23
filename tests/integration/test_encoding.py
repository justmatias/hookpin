from pathlib import Path

from .helpers import run_hookpin_process


def test_non_ascii_comment_survives_pin_update(
    non_ascii_config_and_lock: tuple[Path, Path], non_utf8_environment: dict[str, str]
) -> None:
    config_path, lock = non_ascii_config_and_lock
    original = config_path.read_bytes()
    assert b"pydantic==1.0.0" in original

    subprocess_result = run_hookpin_process(
        config_path, lockfile=lock, environment=non_utf8_environment
    )

    assert subprocess_result.returncode == 1, subprocess_result.stderr
    assert (
        config_path.read_bytes().splitlines() == original.replace(b"1.0.0", b"2.13.4").splitlines()
    )


def test_change_reported_on_cp1252_stdout(
    config_and_lock: tuple[Path, Path], non_utf8_environment: dict[str, str]
) -> None:
    config_path, lock = config_and_lock

    subprocess_result = run_hookpin_process(
        config_path, lockfile=lock, environment=non_utf8_environment
    )

    assert subprocess_result.returncode == 1, subprocess_result.stderr
    assert b"pydantic==1.0.0 -> pydantic==2.13.4" in subprocess_result.stdout
