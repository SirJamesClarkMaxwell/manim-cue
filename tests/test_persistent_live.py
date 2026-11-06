"""D33: model trwałych sesji i walidacja ciągów warstw."""

from pathlib import Path

import pytest
from pydantic import ValidationError
from test_clip_layers import png

from manimcue.slides.config import (
    ClipLayer,
    LiveLayer,
    PresentationConfig,
    SlideConfig,
    SlideType,
)

SCENE = Path(__file__).resolve().parents[1] / "examples" / "live_three.py"


def presentation(tmp_path, *, session_id="panel", video=False, swapped=False):
    from test_clip_layers import make_clip

    base = make_clip(tmp_path / "base.mp4", 1) if video else png(tmp_path / "base.png", (0, 0, 60))
    live = LiveLayer(
        scene_file=SCENE,
        scene_name="ThreePanel",
        rect=(0.5, 0, 0.5, 0.5),
        session_id=session_id,
        enter_cue="flip",
    )
    clip = ClipLayer(file=png(tmp_path / "clip.png", (0, 0, 255)), rect=(0, 0, 0.2, 0.2))
    slides = [
        SlideConfig(
            file=base,
            rev_file=base,
            type=SlideType.Video if video else SlideType.Image,
            layers=[clip, live.model_copy()] if swapped and i == 1 else [live.model_copy(), clip],
        )
        for i in range(3)
    ]
    return PresentationConfig(slides=slides, resolution=(320, 180))


def test_model_roundtrip_legacy_and_runs(tmp_path):
    deck = presentation(tmp_path)
    path = tmp_path / "deck.json"
    deck.to_file(path)
    loaded = PresentationConfig.from_file(path)
    assert loaded.slides[0].layers[0].session_id == "panel"
    assert loaded.slides[0].layers[0].enter_cue == "flip"
    old = deck.model_dump(mode="json")
    for slide in old["slides"]:
        del slide["layers"][0]["session_id"]
        del slide["layers"][0]["enter_cue"]
    assert PresentationConfig.model_validate(old).slides[0].layers[0].session_id is None
    deck.slides[1].layers[0].rect = (0, 0.5, 0.5, 0.5)
    PresentationConfig.model_validate(deck.model_dump())
    deck.slides[1].layers[0].fps = 30
    with pytest.raises(ValidationError, match="slajdy 1, 2"):
        PresentationConfig.model_validate(deck.model_dump())
    # Po przerwie to nowa generacja, więc inny fps jest dozwolony.
    deck.slides[1].layers = []
    deck.slides[2].layers[0].fps = 20
    PresentationConfig.model_validate(deck.model_dump())
    deck.slides[0].layers.append(deck.slides[0].layers[0])
    with pytest.raises(ValidationError, match="slajd 1: duplikat"):
        PresentationConfig.model_validate(deck.model_dump())


@pytest.mark.parametrize(
    "field,value", [("scene_name", "Other"), ("fps", 30), ("rect", (0, 0, 0.4, 0.5))]
)
def test_inconsistent_run_from_file(tmp_path, field, value):
    import json

    deck = presentation(tmp_path).model_dump(mode="json")
    deck["slides"][1]["layers"][0][field] = value
    path = tmp_path / "bad.json"
    path.write_text(json.dumps(deck), encoding="utf-8")
    with pytest.raises(ValidationError, match="slajdy 1, 2"):
        PresentationConfig.from_file(path)
