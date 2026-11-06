"""Faza 3: model warstwy live, miniatura w renderze, kompozycja w playerze.

Testy modelu nie wymagają GUI; render z miniaturą uruchamia scenę GL (`gpu`).
"""

import json
import multiprocessing as mp
import subprocess
import sys
from pathlib import Path, PureWindowsPath

import pytest
from PIL import Image
from pydantic import ValidationError

from manimcue.slides.config import (
    FORMAT_VERSION,
    LiveLayer,
    PresentationConfig,
    SlideConfig,
    SlideType,
)

SCENES_DIR = Path(__file__).parent / "scenes"
UPSTREAM_JSON = Path(__file__).parent / "slides" / "data" / "slides" / "BasicSlide.json"
LIVE_FILE = SCENES_DIR / "live_gl.py"
RED = (255, 0, 0)


def png(path: Path, color: tuple[int, int, int], size: tuple[int, int] = (64, 36)) -> Path:
    Image.new("RGB", size, color).save(path)
    return path


def near(actual, expected, tolerance: int = 40) -> bool:
    return all(abs(a - e) <= tolerance for a, e in zip(actual, expected, strict=False))


# --- model -----------------------------------------------------------------------------


def test_upstream_json_reads_and_saves_current_version(tmp_path: Path) -> None:
    config = PresentationConfig.from_file(UPSTREAM_JSON)
    assert config.version == FORMAT_VERSION
    assert all(slide.layers == [] for slide in config.slides)

    saved = tmp_path / "slides" / "Basic.json"
    saved.parent.mkdir()
    config.to_file(saved)
    assert json.loads(saved.read_text(encoding="utf-8"))["version"] == FORMAT_VERSION


def test_newer_version_is_rejected(tmp_path: Path) -> None:
    obj = json.loads(UPSTREAM_JSON.read_text(encoding="utf-8"))
    obj["version"] = FORMAT_VERSION + 1
    path = tmp_path / "slides" / "Future.json"
    path.parent.mkdir()
    path.write_text(json.dumps(obj), encoding="utf-8")
    with pytest.raises(ValidationError, match="nowszym"):
        PresentationConfig.from_file(path)


@pytest.mark.parametrize(
    "rect",
    [(0.6, 0.0, 0.5, 0.5), (0.0, 0.0, 0.0, 0.5), (-0.1, 0.0, 0.5, 0.5), (0.0, float("nan"), 1, 1)],
)
def test_layer_rect_outside_frame_is_rejected(rect) -> None:
    with pytest.raises(ValidationError, match=r"rect \("):
        LiveLayer(scene_file=LIVE_FILE, scene_name="LiveGLCorners", rect=rect)


def test_layer_size_has_at_least_one_pixel() -> None:
    layer = LiveLayer(scene_file=LIVE_FILE, scene_name="X", rect=(0.0, 0.0, 1e-6, 0.5))
    assert layer.size((1920, 1080)) == (1, 540)


def test_layer_paths_resolve_relative_to_json_from_other_cwd(tmp_path, monkeypatch) -> None:
    deck = tmp_path / "deck"
    (deck / "slides" / "files").mkdir(parents=True)
    png(deck / "slides" / "files" / "clip.png", RED)
    png(deck / "slides" / "files" / "thumb.png", RED)
    (deck / "panel.py").write_text("", encoding="utf-8")
    slide = {
        "file": "slides/files/clip.png",
        "rev_file": "slides/files/clip.png",
        "type": "image",
        "layers": [
            {
                "scene_file": "panel.py",
                "scene_name": "Panel",
                "thumbnail": "slides/files/thumb.png",
            }
        ],
    }
    path = deck / "slides" / "Deck.json"
    path.write_text(json.dumps({"slides": [slide]}), encoding="utf-8")

    monkeypatch.chdir(tmp_path)
    layer = PresentationConfig.from_file(Path("deck/slides/Deck.json")).slides[0].layers[0]
    assert layer.scene_file.resolve() == (deck / "panel.py").resolve()
    assert layer.thumbnail.resolve() == (deck / "slides" / "files" / "thumb.png").resolve()


def live_presentation(tmp_path: Path, resolution=(320, 180)) -> PresentationConfig:
    """Dwa slajdy-obrazy: drugi z warstwą live w prawym górnym rogu i czerwoną miniaturą."""
    base = png(tmp_path / "base.png", (0, 0, 80), resolution)
    thumbnail = png(tmp_path / "thumb.png", RED)
    layer = LiveLayer(
        scene_file=LIVE_FILE,
        scene_name="LiveGLCorners",
        rect=(0.5, 0.0, 0.5, 0.5),
        thumbnail=thumbnail,
    )
    slides = [
        SlideConfig(file=base, rev_file=base, type=SlideType.Image),
        SlideConfig(file=base, rev_file=base, type=SlideType.Image, layers=[layer]),
    ]
    return PresentationConfig(slides=slides, resolution=resolution)


def test_converters_and_copy_reject_live_layers(tmp_path: Path) -> None:
    from manimcue.slides.convert import RevealJS

    config = live_presentation(tmp_path)
    with pytest.raises(ValidationError, match="Prezentacja 1, slajd 2.*LiveGLCorners"):
        RevealJS(presentation_configs=[config])
    with pytest.raises(ValueError, match="slajd 2"):
        config.copy_to(tmp_path)


# --- render z miniaturą (GPU) ----------------------------------------------------------


def render(tmp_path: Path, renderer_args: list[str], scene_file: Path, scene: str):
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "manimcue.slides",
            "render",
            *renderer_args,
            str(scene_file.resolve()),
            scene,
            *(["-ql"] if "--GL" not in renderer_args else ["-l"]),
        ],
        cwd=tmp_path,
        capture_output=True,
        # Rich drukuje traceback ze źródłem (polskie komentarze, ramki) — kodowanie systemowe
        # Windows (cp1252) gubiłoby całe wyjście, a test szuka w nim treści błędu.
        encoding="utf-8",
        errors="replace",
        timeout=600,
        check=False,
    )


def check_thumbnail(tmp_path: Path, scene: str) -> Path:
    """Slajd 2 ma warstwę z miniaturą `LiveGLCorners`: narożniki w swoich kolorach."""
    slides = json.loads((tmp_path / "slides" / f"{scene}.json").read_text(encoding="utf-8"))
    assert slides["version"] == FORMAT_VERSION
    assert slides["slides"][0]["layers"] == []
    (layer,) = slides["slides"][1]["layers"]
    assert layer["scene_name"] == "LiveGLCorners"
    thumbnail = tmp_path / Path(*PureWindowsPath(layer["thumbnail"]).parts)
    image = Image.open(thumbnail).convert("RGB")
    width, height = image.size
    resolution = tuple(slides["resolution"])
    assert (width, height) == (round(resolution[0] / 2), round(resolution[1] / 2))

    from scenes.live_gl import FRAME_HEIGHT, FRAME_WIDTH

    def at(x: float, y: float):
        return image.getpixel(
            (int((0.5 + x / FRAME_WIDTH) * width), int((0.5 - y / FRAME_HEIGHT) * height))
        )

    dx, dy = FRAME_WIDTH / 2 - 1, FRAME_HEIGHT / 2 - 1
    assert near(at(-dx, dy), RED)
    assert near(at(dx, dy), (0, 255, 0))
    assert near(at(-dx, -dy), (0, 0, 255))
    assert near(at(dx, -dy), (255, 255, 255))
    return thumbnail


@pytest.mark.gpu
def test_render_ce_writes_layer_thumbnail_and_caches_it(tmp_path: Path) -> None:
    completed = render(tmp_path, [], SCENES_DIR / "layers_ce.py", "LayersCE")
    assert completed.returncode == 0, completed.stdout + completed.stderr
    thumbnail = check_thumbnail(tmp_path, "LayersCE")

    stamp = thumbnail.stat().st_mtime_ns
    completed = render(tmp_path, [], SCENES_DIR / "layers_ce.py", "LayersCE")
    assert completed.returncode == 0, completed.stdout + completed.stderr
    assert thumbnail.stat().st_mtime_ns == stamp


@pytest.mark.gpu
def test_render_gl_writes_layer_thumbnail(tmp_path: Path) -> None:
    completed = render(tmp_path, ["--GL"], SCENES_DIR / "layers_gl.py", "LayersGL")
    assert completed.returncode == 0, completed.stdout + completed.stderr
    check_thumbnail(tmp_path, "LayersGL")


@pytest.mark.gpu
def test_render_fails_when_layer_scene_raises(tmp_path: Path) -> None:
    completed = render(tmp_path, [], SCENES_DIR / "layers_ce.py", "LayersCEBuildRaises")
    assert completed.returncode != 0
    assert "boom from build" in completed.stdout + completed.stderr
    assert not (tmp_path / "slides" / "LayersCEBuildRaises.json").exists()


@pytest.mark.gpu
def test_capture_times_out_on_slow_build_and_reaps_worker() -> None:
    from manimcue.live_session import LiveSpec, capture_first_frame

    spec = LiveSpec(str(LIVE_FILE.resolve()), "LiveGLSlowBuild", 64, 36)
    with pytest.raises(TimeoutError):
        capture_first_frame(spec, timeout=0.5)
    assert mp.active_children() == []
