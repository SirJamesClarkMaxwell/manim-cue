from collections.abc import Iterator
from pathlib import Path

import pytest
from click.testing import CliRunner

from manimcue.slides.present import present


@pytest.fixture(autouse=True)
def desktop_stub(monkeypatch):
    from manimcue.player import desktop

    def run(manifest, options):
        desktop.start_options(manifest, options)
        desktop.screen_options(options, 1)
        return 0

    monkeypatch.setattr(desktop, "run_desktop", run)


@pytest.fixture(scope="session")
def args(slides_folder: Path) -> Iterator[tuple[str, ...]]:
    yield (
        "--folder",
        str(slides_folder),
        "--skip-all",
        "--playback-rate",
        "25",
        "--verbosity",
        "ERROR",
    )


def test_present(args: tuple[str, ...]) -> None:
    runner = CliRunner()

    with runner.isolated_filesystem():
        results = runner.invoke(present, ["BasicSlide", *args])

        assert results.exit_code == 0
        assert results.stdout == ""


def test_present_unexisting_slide(args: tuple[str, ...]) -> None:
    runner = CliRunner()

    with runner.isolated_filesystem():
        results = runner.invoke(present, ["UnexistingSlide", *args])

        assert results.exit_code != 0
        assert "UnexistingSlide.json does not exist" in results.output


def test_present_full_screen(args: tuple[str, ...]) -> None:
    runner = CliRunner()

    with runner.isolated_filesystem():
        results = runner.invoke(present, ["BasicSlide", "--fullscreen", *args])

        assert results.exit_code == 0
        assert results.stdout == ""


def test_present_hide_mouse(args: tuple[str, ...]) -> None:
    runner = CliRunner()

    with runner.isolated_filesystem():
        results = runner.invoke(present, ["BasicSlide", "--hide-mouse", *args])

        assert results.exit_code == 0
        assert results.stdout == ""


def test_present_ignore_aspect_ratio(args: tuple[str, ...]) -> None:
    runner = CliRunner()

    with runner.isolated_filesystem():
        results = runner.invoke(
            present, ["BasicSlide", "--aspect-ratio", "ignore", *args]
        )

        assert results.exit_code == 0
        assert results.stdout == ""


def test_present_start_at(args: tuple[str, ...]) -> None:
    runner = CliRunner()

    with runner.isolated_filesystem():
        results = runner.invoke(present, ["BasicSlide", "--start-at", "-1,-1", *args])

        assert results.exit_code == 0
        assert results.stdout == ""


def test_present_start_at_invalid(args):
    results = CliRunner().invoke(present, ["BasicSlide", "--start-at", "0,1234", *args])
    assert results.exit_code != 0
    assert "1234" in results.output


def test_present_start_at_scene_number(args: tuple[str, ...]) -> None:
    runner = CliRunner()

    with runner.isolated_filesystem():
        results = runner.invoke(
            present, ["BasicSlide", "BasicSlide", "--start-at-scene-number", "1", *args]
        )

        assert results.exit_code == 0
        assert results.stdout == ""


def test_present_start_at_slide_number(args: tuple[str, ...]) -> None:
    runner = CliRunner()

    with runner.isolated_filesystem():
        results = runner.invoke(
            present, ["BasicSlide", "--start-at-slide-number", "1", *args]
        )

        assert results.exit_code == 0
        assert results.stdout == ""


def test_present_set_screen(args: tuple[str, ...]) -> None:
    runner = CliRunner()

    with runner.isolated_filesystem():
        results = runner.invoke(present, ["BasicSlide", "--screen", "0", *args])

        assert results.exit_code == 0
        assert results.stdout == ""


def test_present_set_invalid_screen(args: tuple[str, ...]) -> None:
    runner = CliRunner()

    with runner.isolated_filesystem():
        results = runner.invoke(present, ["BasicSlide", "--screen", "999", *args])

        assert results.exit_code != 0
        assert "Invalid screen" in results.output
