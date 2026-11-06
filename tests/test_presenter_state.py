"""F5c: proporcje po kompozycji, placeholder i wspólny stan prelegenta."""

from pathlib import Path

import numpy as np
import pytest
from pydantic import ValidationError

from manimcue.slides.config import Config, Key, Keys, key_id


def test_state_key_effective_defaults_and_merge():
    assert key_id("S") in Config().keys.PRESENTER_STATE.ids
    with pytest.raises(ValidationError):
        Keys(NEXT=Key(ids={key_id("S")}))
    left = Keys()
    right = Keys(NEXT=Key(ids={key_id("T")}), PRESENTER_STATE=Key(ids={key_id("Right")}))
    with pytest.raises(ValueError):
        left.merge_with(right)
    assert left.NEXT.ids == {key_id("Right")}


@pytest.mark.gpu
def test_narrow_live_thumbnail_geometry_and_view_reset(tmp_path):
    import time

    from test_live_corpus import is_ready
    from test_live_corpus import pump as live_pump

    from manimcue.live_session import LiveSession, LiveSpec, capture_first_frame

    scene = Path(__file__).parent / "scenes" / "live_gl.py"
    spec = LiveSpec(str(scene.resolve()), "LiveGLFirstFrame", 180, 216)
    thumbnail = capture_first_frame(spec)

    def bounds(frame):
        pixels = np.frombuffer(frame.pixels, dtype=np.uint8).reshape(frame.height, frame.width, 4)
        ys, xs = np.where((pixels[:, :, 0] > 180) & (pixels[:, :, 1] < 40))
        return np.ptp(xs), np.ptp(ys)

    width, height = bounds(thumbnail)
    assert abs(int(width) - int(height)) <= 2
    session = LiveSession()
    session.start(spec)
    try:
        _, frames = live_pump(session, lambda e, f: is_ready(e, f) and bool(f), 30)
        baseline = frames[-1]
        assert baseline.pixels == thumbnail.pixels
        for command in ("view orbit .1 .1", "view pan .1 0", "view pan 0 .1", "view zoom 1"):
            session.send(command)
            _, changed = live_pump(session, lambda e, f: bool(f), 5)
            assert changed[-1].pixels != baseline.pixels
            session.send("view reset")
            _, _restored = live_pump(
                session, lambda e, f: bool(f) and f[-1].pixels == baseline.pixels, 5
            )
    finally:
        session.request_stop()
        until = time.monotonic() + 5
        while session.running and time.monotonic() < until:
            session.poll()
            time.sleep(0.01)


@pytest.mark.gpu
def test_demo_repeated_cue_has_same_end_and_real_animation():
    import time

    from test_live_corpus import is_ready, names
    from test_live_corpus import pump as live_pump

    from manimcue.live_session import LiveSession, LiveSpec

    session = LiveSession()
    session.start(
        LiveSpec(
            str((Path(__file__).parents[1] / "examples/live_three.py").resolve()),
            "ThreePanel",
            180,
            216,
        )
    )
    try:
        live_pump(session, is_ready, 30)
        ends = []
        for _ in range(3):
            session.send("flip")
            events, frames = live_pump(session, lambda e, f: "CUE_DONE flip" in names(e), 8)
            assert len({f.pixels for f in frames}) > 10
            start = next(t for t, n in events if n == "CUE_START flip")
            end = next(t for t, n in events if n == "CUE_DONE flip")
            assert 1.8 < end - start < 3
            ends.append(frames[-1].pixels)
        assert ends[0] == ends[1] == ends[2]
        # Reset po cue i po back ma przywracać kadr graniczny także w wąskim panelu.
        for command in ("view reset", "back"):
            if command == "back":
                session.send(command)
                _, boundary = live_pump(session, lambda e, f: bool(f) and f[-1].boundary, 5)
                home = boundary[-1].pixels
            else:
                home = ends[-1]
            for movement in ("view orbit .1 .1", "view pan .1 0", "view pan 0 .1", "view zoom 1"):
                session.send(movement)
                live_pump(session, lambda e, f, home=home: bool(f) and f[-1].pixels != home, 5)
                session.send("view reset")
                live_pump(session, lambda e, f, home=home: bool(f) and f[-1].pixels == home, 5)
    finally:
        session.request_stop()
        until = time.monotonic() + 5
        while session.running and time.monotonic() < until:
            session.poll()
            time.sleep(0.01)
