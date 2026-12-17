#!/usr/bin/env python3
"""A root process must never lock a log directory's owner out of the log.

Incident (scitex-hub release 14, 2026-12-17): a one-off root command created
the day's ``scitex-YYYY-MM-DD.log`` root:root 0644 inside a directory owned by
uid 1000; the web service (uid 1000) then failed with PermissionError when it
opened its own log and crash-looped for 5.5 minutes.

The root tests need real root (CI containers, ``docker run``); they are
skipped elsewhere. No mocks: real files, real ``chown``.
"""

import logging
import os

import pytest

OWNER = (4321, 4321)
is_root = hasattr(os, "geteuid") and os.geteuid() == 0
needs_root = pytest.mark.skipif(not is_root, reason="needs real root")


def _owned(path):
    st = os.stat(path)
    return st.st_uid, st.st_gid


@pytest.fixture
def foreign_dir(tmp_path):
    d = tmp_path / "scitex"
    d.mkdir()
    os.chown(d, *OWNER)
    return d


@pytest.fixture
def written_log(foreign_dir):
    """Root writes one line to a log two new directories below ``foreign_dir``."""
    from scitex_logging._handlers import create_file_handler

    log = foreign_dir / "logging" / "runtime" / "scitex-2026-12-17.log"
    handler = create_file_handler(str(log))
    handler.emit(logging.makeLogRecord({"msg": "hello", "levelno": 20}))
    handler.close()
    return log


@pytest.fixture
def rolled_over_log(foreign_dir):
    """Root writes enough to a 64-byte log to force rollovers."""
    from scitex_logging._handlers import create_file_handler

    log = foreign_dir / "scitex.log"
    handler = create_file_handler(str(log), max_bytes=64, backup_count=2)
    for i in range(10):
        handler.emit(logging.makeLogRecord({"msg": f"line {i} " + "x" * 40}))
    handler.close()
    return log


@needs_root
def test_root_creates_the_log_owned_by_the_dir_owner(written_log):
    # Arrange
    log = written_log
    # Act
    owner = _owned(log)
    # Assert
    assert owner == OWNER


@needs_root
def test_root_creates_missing_log_dirs_owned_by_the_dir_owner(written_log):
    # Arrange
    dirs = [written_log.parent, written_log.parent.parent]
    # Act
    owners = {_owned(d) for d in dirs}
    # Assert
    assert owners == {OWNER}


@needs_root
def test_root_still_writes_the_record(written_log):
    # Arrange
    log = written_log
    # Act
    text = log.read_text()
    # Assert
    assert "hello" in text


@needs_root
def test_small_max_bytes_produces_a_rotated_backup(rolled_over_log):
    # Arrange
    backup = rolled_over_log.with_name("scitex.log.1")
    # Act
    exists = backup.exists()
    # Assert
    assert exists


@needs_root
def test_the_fresh_file_after_rollover_is_owned_by_the_dir_owner(rolled_over_log):
    # Arrange
    log = rolled_over_log
    # Act
    owner = _owned(log)
    # Assert
    assert owner == OWNER


@needs_root
def test_root_over_a_root_owned_dir_keeps_root(tmp_path):
    # Arrange
    from scitex_logging._handlers import create_file_handler

    log = tmp_path / "own" / "scitex.log"
    # Act
    create_file_handler(str(log)).close()
    # Assert
    assert _owned(log) == (0, 0)


@needs_root
def test_an_existing_file_is_left_as_it_is(foreign_dir):
    # Arrange
    from scitex_logging._handlers import create_file_handler

    log = foreign_dir / "scitex.log"
    log.write_text("")
    os.chown(log, 1111, 1111)
    # Act
    create_file_handler(str(log)).close()
    # Assert
    assert _owned(log) == (1111, 1111)


def test_a_non_root_process_creates_files_as_itself(tmp_path):
    # Arrange
    from scitex_logging._handlers import create_file_handler

    log = tmp_path / "a" / "b" / "scitex.log"
    # Act
    create_file_handler(str(log)).close()
    # Assert
    assert _owned(log) == (os.getuid(), os.getgid())
