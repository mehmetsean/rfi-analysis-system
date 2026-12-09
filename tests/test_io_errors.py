import os
from pathlib import Path
from typing import Any

import pytest

from rfikit import io as rio
from rfikit.io import InputError, read_rfis, read_text


def test_read_error_after_open(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    path = tmp_path / "notes.txt"
    path.write_text("IEEE 80", encoding="utf-8")

    def broken(*args: Any, **kwargs: Any) -> Any:
        raise OSError("read failed")

    monkeypatch.setattr(rio.os, "fdopen", broken)
    with pytest.raises(InputError) as error:
        read_text(path)
    assert str(error.value) == (
        "notes.txt: file cannot be read, check the file permissions"
    )


def test_read_error_closes_the_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = tmp_path / "notes.txt"
    path.write_text("IEEE 80", encoding="utf-8")
    closed: list[int] = []
    real_close = os.close

    def broken(*args: Any, **kwargs: Any) -> Any:
        raise OSError("read failed")

    def close(fd: int) -> None:
        closed.append(fd)
        real_close(fd)

    monkeypatch.setattr(rio.os, "fdopen", broken)
    monkeypatch.setattr(rio.os, "close", close)
    with pytest.raises(InputError):
        read_text(path)
    assert len(closed) == 1


def test_bad_quote_in_header(tmp_path: Path) -> None:
    path = tmp_path / "rfis.csv"
    path.write_text('"rfi_id"x,subject,question\n1,a,b\n', encoding="utf-8")
    with pytest.raises(InputError) as error:
        read_rfis(path)
    message = str(error.value)
    assert message.startswith("rfis.csv: bad CSV: ")
    assert message.endswith(", check the quotes in the file")


def test_remove_missing_file_is_quiet(tmp_path: Path) -> None:
    rio._remove(str(tmp_path / "gone.tmp"))
    assert not (tmp_path / "gone.tmp").exists()


def test_remove_deletes_file(tmp_path: Path) -> None:
    path = tmp_path / "left.tmp"
    path.write_text("x", encoding="utf-8")
    rio._remove(str(path))
    assert not path.exists()
