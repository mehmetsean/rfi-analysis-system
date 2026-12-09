import os
import stat
from pathlib import Path

import pytest

from rfikit.cite import extract
from rfikit.cli import check_folder
from rfikit.io import InputError
from rfikit.synth.cites import _noised
from rfikit.synth.files import _replace_file
from rfikit.synth.forms import Rendered
from rfikit.synth.params import GenParams
from rfikit.synth.rng import Rng
from rfikit.types import Designation


def keys(text: str) -> list[str]:
    return [c.designation.key() for c in extract(text)]


def test_upper_body_with_spaced_lower_letter_is_not_a_citation() -> None:
    assert keys("Per IEEE c 37.2 relays") == []


def test_spaced_letter_is_fine_when_it_matches_the_body_case() -> None:
    assert keys("Per IEEE C 37.2 relays") == ["IEEE C37.2"]
    assert keys("per ieee c 37.2 relays") == ["IEEE C37.2"]


def test_list_stops_at_an_item_that_is_not_a_citation() -> None:
    found = extract("Per IEEE 80, c 37 and 81")
    assert [c.designation.key() for c in found][:1] == ["IEEE 80"]
    assert all(c.text != "c 37" for c in found)


def test_inferred_citation_gets_no_noise() -> None:
    item = Rendered(
        text="C37.2",
        designation=Designation("IEEE", "C37.2", ()),
        number_at=0,
        word=(-1, -1),
        catalog="real",
        inferred=True,
    )
    params = GenParams(noise_rate=1.0)
    for seed in range(5):
        assert _noised(Rng(seed), params, item, True) == (item, "")


def test_replace_file_writes_bytes_and_leaves_no_temp(tmp_path: Path) -> None:
    target = tmp_path / "a.txt"
    target.write_bytes(b"old")
    _replace_file(target, b"new")
    assert target.read_bytes() == b"new"
    assert [p.name for p in tmp_path.iterdir()] == ["a.txt"]
    old = os.umask(0)
    os.umask(old)
    assert stat.S_IMODE(target.stat().st_mode) == 0o666 & ~old


def test_replace_file_keeps_the_first_error_when_cleanup_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def no_replace(src: str, dst: Path) -> None:
        raise OSError("replace failed")

    def no_unlink(path: str) -> None:
        raise OSError("unlink failed")

    monkeypatch.setattr("rfikit.synth.files.os.replace", no_replace)
    monkeypatch.setattr("rfikit.synth.files.os.unlink", no_unlink)
    with pytest.raises(OSError, match="replace failed"):
        _replace_file(tmp_path / "a.txt", b"x")
    assert not (tmp_path / "a.txt").exists()


def test_check_folder_reports_a_folder_it_cannot_list(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def no_list(self: Path) -> None:
        raise PermissionError("denied")

    monkeypatch.setattr(Path, "iterdir", no_list)
    with pytest.raises(InputError, match="cannot be written"):
        check_folder(tmp_path)


def test_check_folder_refuses_a_folder_with_files(tmp_path: Path) -> None:
    (tmp_path / "x.txt").write_text("x", encoding="utf-8")
    with pytest.raises(InputError, match="not empty"):
        check_folder(tmp_path)
    check_folder(tmp_path / "new")
