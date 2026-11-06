"""Model warstw z plików: format, interpolacja i walidacja długości (D29-D31)."""

import json
from pathlib import Path

import av
import numpy as np
import pytest
from PIL import Image
from pydantic import ValidationError

from manimcue.media import check_layer_durations, video_info
from manimcue.slides.config import (
    FORMAT_VERSION,
    BaseSlideConfig,
    ClipLayer,
    Keyframe,
    LiveLayer,
    PresentationConfig,
    PreSlideConfig,
    SlideConfig,
    SlideType,
    slide_file,
)

LIVE_FILE = Path(__file__).parent / "scenes" / "live_gl.py"
RED, GREEN = (255, 0, 0), (0, 255, 0)


def png(path: Path, color, size=(32, 18)) -> Path:
    Image.new("RGB", size, color).save(path)
    return path


def make_clip(path: Path, seconds: float, fps: int = 30, color=RED, size=(64, 36)) -> Path:
    """Klip jednego koloru; ostatnia klatka zielona (do sprawdzania końca)."""
    count = round(seconds * fps)
    with av.open(str(path), "w") as out:
        stream = out.add_stream("mpeg4", rate=fps)
        stream.width, stream.height = size
        stream.pix_fmt = "yuv420p"
        array = np.zeros((size[1], size[0], 3), np.uint8)
        for index in range(count):
            array[:] = color if index < count - 1 else GREEN
            for packet in stream.encode(av.VideoFrame.from_ndarray(array, format="rgb24")):
                out.mux(packet)
        for packet in stream.encode():
            out.mux(packet)
    return path


# --- model -----------------------------------------------------------------------------


def test_v2_layer_without_kind_reads_as_live(tmp_path: Path) -> None:
    (tmp_path / "slides").mkdir()
    base = png(tmp_path / "slides" / "base.png", RED)
    layer = {"scene_file": str(LIVE_FILE), "scene_name": "LiveGLCorners"}
    slide = {"file": str(base), "rev_file": str(base), "type": "image", "layers": [layer]}
    path = tmp_path / "slides" / "Old.json"
    path.write_text(json.dumps({"version": 2, "slides": [slide]}), encoding="utf-8")
    config = PresentationConfig.from_file(path)
    assert isinstance(config.slides[0].layers[0], LiveLayer)

    config.to_file(path)
    saved = json.loads(path.read_text(encoding="utf-8"))
    assert saved["version"] == FORMAT_VERSION
    assert saved["slides"][0]["layers"][0]["kind"] == "live"


def test_mixed_layers_survive_slide_pipeline(tmp_path: Path) -> None:
    """next_slide → PreSlideConfig → SlideConfig → JSON → from_file, mieszane rodzaje."""
    (tmp_path / "slides").mkdir()
    base = png(tmp_path / "slides" / "base.png", RED)
    clip = make_clip(tmp_path / "clip.mp4", 1.0)
    layers = [
        ClipLayer(
            file=clip,
            rect=(-0.5, 0.0, 0.5, 0.5),
            keyframes=[
                Keyframe(t=0, rect=(-0.5, 0, 0.5, 0.5)),
                Keyframe(t=1, rect=(0.5, 0, 0.5, 0.5)),
            ],
        ),
        LiveLayer(scene_file=LIVE_FILE, scene_name="LiveGLCorners", rect=(0, 0, 0.5, 0.5)),
        {"kind": "clip", "file": str(base), "rect": (0.5, 0.5, 0.5, 0.5)},
    ]
    pre = PreSlideConfig.from_base_slide_config_and_animation_indices(
        BaseSlideConfig(layers=layers), 0, 1
    )
    slide = SlideConfig.from_pre_slide_config_and_files(pre, base, base)
    path = tmp_path / "slides" / "Mixed.json"
    PresentationConfig(slides=[slide]).to_file(path)
    loaded = PresentationConfig.from_file(path).slides[0].layers
    assert [type(layer) for layer in loaded] == [ClipLayer, LiveLayer, ClipLayer]
    assert loaded[0].is_video and not loaded[2].is_video
    assert loaded[0].keyframes[1].rect == (0.5, 0, 0.5, 0.5)


@pytest.mark.parametrize(
    "layer",
    [
        {"kind": "clip", "rect": (0, 0, 1, 1)},
        {"kind": "live", "file": "x.png"},
        {"kind": "other", "file": "x.png"},
    ],
)
def test_invalid_layers_are_rejected(layer, tmp_path: Path) -> None:
    with pytest.raises(ValidationError):
        BaseSlideConfig(layers=[layer])


def test_keyframes_and_rates_are_validated(tmp_path: Path) -> None:
    image = png(tmp_path / "i.png", RED)
    with pytest.raises(ValidationError, match="rosnąć"):
        ClipLayer(
            file=image,
            keyframes=[Keyframe(t=1, rect=(0, 0, 1, 1)), Keyframe(t=1, rect=(0, 0, 1, 1))],
        )
    with pytest.raises(ValidationError, match="nieujemne"):
        Keyframe(t=float("nan"), rect=(0, 0, 1, 1))
    with pytest.raises(ValidationError, match="dodatnie"):
        ClipLayer(file=image, playback_rate=0)
    # Klip może wjechać spoza kadru; live nie, bo prostokąt wyznacza rozdzielczość renderu.
    ClipLayer(file=image, rect=(-0.5, 0, 0.5, 0.5))
    with pytest.raises(ValidationError):
        LiveLayer(scene_file=LIVE_FILE, scene_name="X", rect=(-0.5, 0, 0.5, 0.5))


def test_rect_at_interpolates_and_clamps(tmp_path: Path) -> None:
    layer = ClipLayer(
        file=png(tmp_path / "i.png", RED),
        keyframes=[Keyframe(t=1, rect=(0, 0, 0.2, 0.2)), Keyframe(t=3, rect=(0.4, 0.2, 0.6, 0.6))],
    )
    assert layer.rect_at(0) == (0, 0, 0.2, 0.2)
    assert layer.rect_at(2) == pytest.approx((0.2, 0.1, 0.4, 0.4))
    assert layer.rect_at(9) == (0.4, 0.2, 0.6, 0.6)


def test_slide_file_from_other_cwd(tmp_path: Path, monkeypatch) -> None:
    deck = tmp_path / "deck"
    (deck / "slides" / "files").mkdir(parents=True)
    png(deck / "slides" / "files" / "a1b2.png", RED)
    slide = {"file": "slides/files/a1b2.png", "rev_file": "slides/files/a1b2.png", "type": "image"}
    (deck / "slides" / "Other.json").write_text(json.dumps({"slides": [slide]}), encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    assert (
        slide_file("deck/slides/Other.json", 0)
        == (deck / "slides" / "files" / "a1b2.png").resolve()
    )


# --- walidacja długości ------------------------------------------------------------------


def slide_with(base: Path, layers, base_type=SlideType.Video) -> SlideConfig:
    return SlideConfig(file=base, rev_file=base, type=base_type, layers=layers)


def test_durations_equal_unequal_and_exempt(tmp_path: Path) -> None:
    base = make_clip(tmp_path / "base.mp4", 2.0, fps=30)
    same = make_clip(tmp_path / "same.mp4", 2.0, fps=24)
    short = make_clip(tmp_path / "short.mp4", 1.0)
    assert video_info(same) == pytest.approx((2.0, 24.0), abs=0.05)

    check_layer_durations(slide_with(base, [ClipLayer(file=same)]))
    check_layer_durations(slide_with(base, [ClipLayer(file=short, playback_rate=0.5)]))
    with pytest.raises(ValueError, match=r"short\.mp4.*1\.000 s.*base\.mp4 2\.000 s"):
        check_layer_durations(slide_with(base, [ClipLayer(file=short)]), "Slajd 1: ")
    # Zwolnione: pętla, obraz, baza statyczna.
    check_layer_durations(slide_with(base, [ClipLayer(file=short, loop=True)]))
    check_layer_durations(slide_with(base, [ClipLayer(file=png(tmp_path / "i.png", RED))]))
    image_base = png(tmp_path / "b.png", RED)
    check_layer_durations(slide_with(image_base, [ClipLayer(file=short)], SlideType.Image))
