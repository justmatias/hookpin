import os
import sys
from pathlib import Path

import pytest

from hookpin.config_updater import update_config


def test_long_line_unchanged(stale_config: Path, stale_lock: dict[str, str]) -> None:
    original = stale_config.read_bytes()
    assert b"pkg==1.0" in original

    update_config(stale_config, lock=stale_lock)

    expected = original.replace(b"pkg==1.0", b"pkg==2.0")
    assert stale_config.read_bytes().splitlines() == expected.splitlines()


@pytest.mark.usefixtures("_fail_dump_partway")
def test_failed_dump_leaves_config_unchanged(
    stale_config: Path, stale_lock: dict[str, str]
) -> None:
    original = stale_config.read_bytes()

    with pytest.raises(OSError, match="dump failed"):
        update_config(stale_config, lock=stale_lock)

    assert stale_config.read_bytes() == original
    assert os.listdir(stale_config.parent) == [stale_config.name]


@pytest.mark.parametrize("line_ending", [b"\n", b"\r\n"], ids=["lf", "crlf"])
def test_line_endings_preserved(
    stale_config: Path, stale_lock: dict[str, str], line_ending: bytes
) -> None:
    original = stale_config.read_bytes().replace(b"\n", line_ending)
    stale_config.write_bytes(original)

    update_config(stale_config, lock=stale_lock)

    assert stale_config.read_bytes() == original.replace(b"pkg==1.0", b"pkg==2.0")


@pytest.mark.skipif(sys.platform == "win32", reason="POSIX permission bits")
def test_permissions_preserved(stale_config: Path, stale_lock: dict[str, str]) -> None:
    stale_config.chmod(0o644)

    update_config(stale_config, lock=stale_lock)

    assert stale_config.stat().st_mode & 0o777 == 0o644


@pytest.mark.skipif(sys.platform == "win32", reason="symlinks need extra privileges")
def test_symlinked_config_stays_a_symlink(stale_config: Path, stale_lock: dict[str, str]) -> None:
    link = stale_config.with_name("link.yaml")
    link.symlink_to(stale_config)

    update_config(link, lock=stale_lock)

    assert link.is_symlink()
    assert b"pkg==2.0" in stale_config.read_bytes()
