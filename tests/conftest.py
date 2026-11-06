"""Ustawienia wspólne dla wszystkich testów."""

import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def write_manim_config(directory: Path) -> Path:
    """Izolowane cwd także potrzebuje zapisywalnego cache GL, bez zmian w Manimie."""
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / "custom_config.yml"
    cache = (ROOT / ".cache" / "manimgl").as_posix()
    path.write_text(
        f"camera:\n  background_color: '#000000'\ndirectories:\n  cache: {cache}\n",
        encoding="utf-8",
    )
    return path


@pytest.fixture(autouse=True)
def temporary_manim_config(tmp_path, monkeypatch, request):
    write_manim_config(tmp_path)
    # Spawn dziedziczy cwd, ale nie konfigurację singletonu ManimGL z procesu pytesta.
    if request.node.path.stem.startswith("test_live") or request.node.path.stem in (
        "test_imgui_live_checkpoint",
        "test_imgui_prefetch",
        "test_presenter_state",
        "test_preview_alpha_border",
    ):
        monkeypatch.chdir(tmp_path)


# Powtórzenia wytrzymałościowe z kryteriów odbioru i renderujące wideo testy upstreamu
# manim-slides: dowód odbioru fazy, nie regresja na każdy przebieg (ok. 190 s z 685 s).
# Domyślnie pomijane (addopts w pyproject.toml); pełny przebieg: `pytest -m ""`.
SLOW = (
    "test_d48_window_measurement",
    "test_thirty_restore_trials",
    "test_rapid_twenty_roundtrips",
    "test_twenty_restarts",
    "test_ten_common_starts_base_clip_live",
)


def pytest_collection_modifyitems(config, items):
    for item in items:
        if (
            item.name.startswith("test_d48_window_measurement")
            and not Path(os.environ.get("MANIMCUE_D48_DECK", "slides/Demo.json")).is_file()
        ):
            item.add_marker(
                pytest.mark.skip(
                    reason="Pomiar D48 wymaga wyrenderowanego decku MANIMCUE_D48_DECK i odblokowanego ekranu (próba Claude)"
                )
            )
        if item.name.startswith(SLOW) or item.path == ROOT / "tests" / "slides" / "test_slide.py":
            item.add_marker(pytest.mark.slow)


# manimgl przy imporcie parsuje sys.argv własnym argparse (manimlib/config.py, parse_cli)
# i kończy proces na każdej nieznanej mu opcji pytesta (-x, -k, --ignore...). Upstream
# manim-slides podmienia argv wokół importu w pojedynczych testach; tutaj raz, dla całej sesji.
# Pytest swoje argumenty ma już w tym momencie sparsowane.
#
# --config_file: testy upstreamu zakładają czarne tło z custom_config.yml, który manimgl
# czyta z katalogu roboczego — w upstreamie leży w korzeniu repo. Tutaj nie kładziemy go
# do korzenia, bo zmieniłby tło LiveScene przy zwykłym uruchomieniu.
sys.argv = [
    sys.argv[0],
    "--config_file",
    str(write_manim_config(ROOT / ".tmp" / "pytest-config")),
]

# Konfiguracja manimgl to singleton liczony przy pierwszym imporcie. Inicjalizujemy go tu,
# bo slides/slide/manimlib.py przed własnym importem podmienia argv na [__file__] i zgubiłby
# --config_file, gdyby był pierwszy.
import manimlib.config  # noqa: F401
