"""F5d-f: piksele podglądu, alfa GL/PNG, ciągi i role obwódki."""

import math
import subprocess
import sys
from pathlib import Path

import pytest
from PIL import Image
from pydantic import ValidationError
from test_clip_layers import png

from manimcue.slides.config import (
    BorderStyle,
    LiveLayer,
    PresentationConfig,
    SlideConfig,
)

SCENE = Path(__file__).parent / "scenes" / "live_alpha.py"


@pytest.mark.parametrize("value", [-1, 1.1, math.inf, math.nan])
def test_opacity_and_border_validation(value):
    with pytest.raises(ValidationError):
        LiveLayer(scene_file=SCENE, scene_name="EmptyAlpha", background_opacity=value)
    with pytest.raises(ValidationError):
        BorderStyle(opacity=value)
    if value < 0 or not math.isfinite(value):
        with pytest.raises(ValidationError):
            BorderStyle(width=value)


def test_models_without_qt_and_roundtrip(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            "-c",
            (
                "import sys; from manimcue.slides import BorderStyle; "
                "BorderStyle(color='rgba(12, 34, 56, 0.5)'); "
                "assert not any(x.startswith(('qtpy', 'PySide6')) for x in sys.modules)"
            ),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    base = png(tmp_path / "base.png", (0, 0, 255))
    layer = LiveLayer(
        scene_file=SCENE,
        scene_name="EmptyAlpha",
        session_id="a",
        active_border=BorderStyle(color="#00ffff80", width=9, opacity=0.5),
    )
    slide = SlideConfig(file=base, rev_file=base, layers=[layer])
    deck = PresentationConfig(slides=[slide, slide.model_copy(deep=True)])
    assert PresentationConfig.model_validate_json(deck.model_dump_json()) == deck
    deck.slides[1].layers[0].background_opacity = 0
    with pytest.raises(ValidationError, match="niespójna"):
        PresentationConfig.model_validate(deck.model_dump())
    deck.slides.insert(1, SlideConfig(file=base, rev_file=base))
    PresentationConfig.model_validate(deck.model_dump())
    assert LiveLayer(scene_file=SCENE, scene_name="EmptyAlpha").active_border.width == 6


@pytest.mark.gpu
@pytest.mark.parametrize("opacity", [0, 0.5, 1])
@pytest.mark.parametrize("scene,rgb", [("EmptyAlpha", (51, 102, 153)), ("EmptyBlack", (0, 0, 0))])
def test_gl_background_bars_and_composition(opacity, scene, rgb):
    from manimcue.live_session import LiveSpec, capture_first_frame

    frame = capture_first_frame(LiveSpec(str(SCENE.resolve()), scene, 160, 160, 60, opacity))
    image = Image.frombytes("RGBA", (160, 160), frame.pixels)
    target = Image.alpha_composite(Image.new("RGBA", image.size, (200, 100, 50, 255)), image)
    expected = tuple(round(a * opacity + b * (1 - opacity)) for a, b in zip(rgb, (200, 100, 50)))
    for y in (5, 80, 155):
        assert abs(image.getpixel((80, y))[3] - round(255 * opacity)) <= 1
        assert image.getpixel((80, y))[:3] == rgb
        assert all(abs(a - b) <= 2 for a, b in zip(target.getpixel((80, y))[:3], expected))


@pytest.mark.gpu
def test_thumbnail_cache_tracks_opacity(tmp_path):
    from types import SimpleNamespace

    from manimcue.slides.slide.base import BaseSlide

    holder = SimpleNamespace(_resolution=(160, 160))
    layer = LiveLayer(scene_file=SCENE, scene_name="EmptyAlpha", background_opacity=0)
    first = BaseSlide._live_thumbnail(holder, layer, tmp_path, True)
    layer.background_opacity = 0.5
    second = BaseSlide._live_thumbnail(holder, layer, tmp_path, True)
    assert first != second
    for y in (5, 80, 155):
        assert Image.open(first).getpixel((80, y))[3] == 0
        assert abs(Image.open(second).getpixel((80, y))[3] - 128) <= 1
