"""Regresje 11a: rzeczywisty transport, dekodery i tekstury playera ImGui."""

import statistics
import time
from pathlib import Path

import pytest
from test_clip_layers import make_clip, png

from manimcue.player.app import App
from manimcue.player.live import LiveController

SCENES = Path(__file__).parent / "scenes"
pytestmark = pytest.mark.gpu


@pytest.fixture(params=["manimgl", "ce-cairo"])
def engine(request):
    return request.param


@pytest.fixture
def app_factory(tmp_path, monkeypatch):
    import moderngl

    monkeypatch.chdir(tmp_path)
    context = moderngl.create_standalone_context()
    apps = []

    def make(
        engine="manimgl",
        *,
        cue="move",
        session_id="panel",
        swapped=False,
        video=False,
        layers=None,
        **options,
    ):
        base = (
            make_clip(tmp_path / "base.mp4", 1) if video else png(tmp_path / "base.png", (0, 0, 60))
        )
        clip = (
            make_clip(tmp_path / "clip.mp4", 1)
            if video
            else png(tmp_path / "clip.png", (0, 0, 255))
        )
        live = {
            "kind": "live",
            "engine": engine,
            "scene_file": str(
                SCENES / ("checkpoint_ce.py" if engine == "ce-cairo" else "checkpoint_gl.py")
            ),
            "scene_name": "Panel",
            "session_id": session_id,
            "enter_cue": cue,
            "rect": [0.5, 0, 0.5, 0.5],
        }
        overlay = {
            "kind": "video" if video else "image",
            "file": str(clip),
            "rect": [0, 0.5, 0.5, 0.5],
        }
        slides = []
        for i in range(4):
            current = (
                layers
                if layers is not None
                else ([overlay, live] if swapped and i == 1 else [live, overlay])
            )
            slides.append(
                {
                    "kind": "video" if video else "image",
                    "file": str(base),
                    "rev_file": str(base),
                    "layers": current,
                }
            )
        manifest = {"version": 1, "resolution": [320, 180], "presentations": [{"slides": slides}]}
        # Bez prefetch: te próby mierzą bieżące wejście, prefetch ma osobny zestaw.
        app = App(
            manifest, {"show_info": False, "prefetch": False, **options}, live=LiveController()
        )
        apps.append(app)
        return app

    make.context = context
    yield make
    for app in apps:
        from manimcue.player.sources_av import close_pool

        close_pool()
        app.dispatch({"type": "quit"}, time.monotonic())
        pump(app, lambda app=app: app.closed, timeout=12)
        app.drop_all()
        app.after_render()
    from manimcue.player.sources_av import close_pool, process_counts

    close_pool()
    deadline = time.monotonic() + 12
    while process_counts()["total"] and time.monotonic() < deadline:
        time.sleep(0.01)
    context.release()


def pump(app, predicate, timeout=15):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        app.tick(time.monotonic())
        app.after_render()
        if predicate():
            return
        time.sleep(0.002)
    raise AssertionError(
        (
            app.state["index"],
            app.state["preparing"],
            app.presenter_snapshot(time.monotonic()).get("histories"),
            app.errors,
            app.live.failed,
        )
    )


def settled(app):
    # Status końca cue może dotrzeć przed przyjęciem jego ostatniego obrazu.
    return (
        not app.state["preparing"]
        and all(
            not h.reserved
            and not h.waiting
            and not h.boundaries
            and all(e.cue_state not in ("sent", "started") for e in h.stack)
            for h in app.live.histories.values()
        )
        and all(
            index in app.live.failed
            or (session in app.live.frames and app.live.frames[session].boundary)
            for index, session in app.live.sessions.items()
        )
    )


def dispatch(app, action, wait=True):
    if action == "quit":
        from manimcue.player.sources_av import close_pool

        close_pool()
    app.dispatch({"type": action}, time.monotonic())
    if wait:
        pump(app, lambda: settled(app))


def pixels(app, index=0):
    from OpenGL import GL

    lease = app.frames[str(index)]["lease"]
    GL.glBindTexture(GL.GL_TEXTURE_2D, lease.texture)
    return bytes(GL.glGetTexImage(GL.GL_TEXTURE_2D, 0, GL.GL_RGBA, GL.GL_UNSIGNED_BYTE))


def manual(app, command, index=0):
    session = app.live.sessions[index]
    before = app.live.frames[session].frame_id
    session.send(command)
    pump(
        app,
        lambda: app.live.frames[session].frame_id > before and app.live.frames[session].boundary,
    )


def record(session):
    commands = []
    original = session.send

    def send(command):
        commands.append(command)
        original(command)

    session.send = send
    return commands


def test_checkpoint_pause_replay_reserves_keyboard_and_view(app_factory, engine):
    app = app_factory(engine)
    pump(app, lambda: settled(app))
    dispatch(app, "next", False)
    dispatch(app, "pause", False)
    pump(app, lambda: not app.state["preparing"])
    session = app.live.sessions[0]
    assert app.live.histories[session].reserved
    app.live.active = 0
    commands = record(session)
    for command in ("next", "back", "view zoom 1", "view reset"):
        app.live.send(command)
    assert not commands
    dispatch(app, "pause")
    assert sum(c.startswith("enter ") for c in commands) == 1
    dispatch(app, "replay", False)
    dispatch(app, "pause", False)
    pump(app, lambda: not app.state["preparing"])
    assert app.live.histories[session].reserved
    commands.clear()
    app.live.send("next")
    assert not commands
    dispatch(app, "pause")
    assert sum(c.startswith("enter ") for c in commands) == 1


def test_rapid_twenty_roundtrips_keep_session_and_uploaded_image(app_factory, engine):
    app = app_factory(engine, swapped=True)
    pump(app, lambda: settled(app))
    session = app.live.sessions[0]
    baseline = pixels(app)
    sent = record(session)
    for _ in range(20):
        sent.clear()
        dispatch(app, "next", False)
        dispatch(app, "previous", False)
        assert "wejście anulowane" in app.live.histories[session].status
        pump(app, lambda: settled(app))
        assert not any(command.startswith("enter ") for command in sent)
        assert app.live.sessions[0] is session
        assert pixels(app) == baseline
        assert not app.live.histories[session].degraded


def test_ready_without_cue_does_not_claim_waiting_cue(app_factory, engine):
    app = app_factory(engine, cue=None, start_paused=True)
    pump(app, lambda: not app.state["preparing"])
    history = next(iter(app.live.histories.values()))
    assert history.reserved and not app.live.cues
    assert "cue czeka" not in str(app.presenter_snapshot(time.monotonic()))
    dispatch(app, "pause")


def test_multiple_previous_branch_reverse_replay_and_no_cue(app_factory, engine):
    app = app_factory(engine)
    pump(app, lambda: settled(app))
    manual(app, "paint")
    left = pixels(app)
    dispatch(app, "next")
    middle = pixels(app)
    dispatch(app, "next")
    dispatch(app, "previous")
    assert pixels(app) == middle
    dispatch(app, "previous")
    assert pixels(app) == left
    dispatch(app, "next")
    assert pixels(app) == middle
    dispatch(app, "next")
    dispatch(app, "reverse")
    assert app.state["reverse"]
    dispatch(app, "replay")
    assert app.state["reverse"]
    dispatch(app, "next")
    app.manifest["presentations"][0]["slides"][2]["layers"][0]["enter_cue"] = None
    before = pixels(app)
    dispatch(app, "next")
    assert pixels(app) == before
    manual(app, "paint")
    dispatch(app, "replay")
    assert pixels(app) == before


@pytest.mark.parametrize("failure", ["missing", "unsupported", "limit", "restore_failed"])
def test_degradation_preserves_uploaded_image_and_liveness(app_factory, engine, failure):
    app = app_factory(engine)
    pump(app, lambda: settled(app))
    session = app.live.sessions[0]
    history = app.live.histories[session]
    if failure == "missing":
        history.command("drop_checkpoint", history.stack[-1].checkpoint)
        app.live._flush(session, history)
        until = time.monotonic() + 0.1
        pump(app, lambda: time.monotonic() > until)
    else:
        manual(app, "fail_restore" if failure == "restore_failed" else failure)
    before = pixels(app)
    sent = record(session)
    dispatch(app, "replay", False)
    pump(app, lambda: not app.state["preparing"] and bool(history.degraded))
    assert failure in str(app.presenter_snapshot(time.monotonic()))
    assert pixels(app) == before
    assert not any(c.startswith("enter ") for c in sent)
    if failure == "restore_failed":
        pump(app, lambda: not session.running)
        assert session._shm is None
    else:
        assert session.running and not session.stopping


def test_shutdown_during_restore_releases_socket_and_shm(app_factory, engine):
    app = app_factory(engine)
    pump(app, lambda: settled(app))
    dispatch(app, "next")
    session = app.live.sessions[0]
    dispatch(app, "replay", False)
    pump(app, lambda: app.live.histories[session].started_restore is not None)
    dispatch(app, "quit", False)
    pump(app, lambda: app.closed)
    assert not session.running and session._shm is None and session._socket is None


def test_file_first_frames_wait_behind_restore(app_factory, engine):
    app = app_factory(engine, video=True)
    pump(app, lambda: settled(app))
    dispatch(app, "next")
    dispatch(app, "replay", False)
    pump(app, lambda: "base" in app.frames and "1" in app.frames)
    assert app.state["preparing"]
    assert all(app.frames[key]["pts"] == 0 for key in ("base", "1"))
    first = {key: app.frames[key]["rgba"] for key in ("base", "1")}
    until = time.monotonic() + 0.15
    pump(app, lambda: time.monotonic() > until)
    assert app.state["preparing"]
    assert all(app.frames[key]["rgba"] == value for key, value in first.items())
    pump(app, lambda: settled(app))


@pytest.mark.parametrize("automatic", ["auto_next", "skip_all"])
def test_reverse_callback_preserves_live_without_new_cue(app_factory, engine, automatic):
    app = app_factory(engine, video=True, start_paused=True, start_at_slide_number=1)
    pump(app, lambda: not app.state["preparing"])
    dispatch(app, "reverse", False)
    pump(app, lambda: not app.state["preparing"])
    history = next(iter(app.live.histories.values()))
    request = history.request
    app.state["skip_all"] = automatic == "skip_all"
    app._slide()["auto_next"] = automatic == "auto_next"
    dispatch(app, "eof", False)
    assert not app.state["reverse"] and app.state["index"] == [0, 0]
    assert history.request == request and not app.live.cues


def test_thirty_restore_trials_upload_and_gui_poll(app_factory, engine, tmp_path):
    import json

    app = app_factory(engine)
    pump(app, lambda: settled(app))
    dispatch(app, "next")
    session = app.live.sessions[0]
    rows, polls, reads = [], [], []
    original_poll, original_read = session.poll, session.try_read_frame
    current = None

    def poll():
        began = time.perf_counter()
        result = original_poll()
        if current is not None and any(event.startswith("RESTORE_START ") for event in result):
            current["restore_started"] = time.perf_counter()
        polls.append(1000 * (time.perf_counter() - began))
        return result

    def read(**kwargs):
        began = time.perf_counter()
        result = original_read(**kwargs)
        reads.append(1000 * (time.perf_counter() - began))
        return result

    session.poll, session.try_read_frame = poll, read
    for _ in range(30):
        began = time.perf_counter()
        current = {}
        seen = set()
        original_upload = app.uploader

        def counted(frame, original_upload=original_upload, seen=seen):
            lease = original_upload(frame)
            pending = app.live.pending.get(session)
            if pending is not None and not pending.boundary:
                seen.add(frame["rgba"])
            return lease

        app.uploader = counted
        dispatch(app, "replay", False)
        pump(app, lambda: not app.live.histories[session].waiting)
        finished = time.perf_counter()
        latency = (finished - current["restore_started"]) * 1000
        request_latency = (finished - began) * 1000
        interior_frames = len(seen)
        pump(app, lambda: settled(app))
        app.uploader = original_upload
        rows.append(
            {
                "boundary_ms": latency,
                "request_to_boundary_ms": request_latency,
                "different_frames": interior_frames,
            }
        )
    values = sorted(row["boundary_ms"] for row in rows)
    result = {
        "engine": engine,
        "trials": rows,
        "p50_ms": statistics.median(values),
        "p95_ms": values[28],
        "poll_max_ms": max(polls),
        "read_max_ms": max(reads),
    }
    (tmp_path / "restore.json").write_text(json.dumps(result), encoding="utf-8")
    assert all(row["different_frames"] > 1 for row in rows)
    assert all(500 <= value <= 700 for value in values)
    assert all(500 <= row["request_to_boundary_ms"] <= 700 for row in rows)
    assert max(polls) < 50 and max(reads) < 50


def test_persistent_remap_pid_image_and_focus(app_factory, engine):
    app = app_factory(engine, swapped=True)
    pump(app, lambda: settled(app))
    session = app.live.sessions[0]
    pid = session._process.pid
    before = pixels(app)
    app.live.active = 0
    dispatch(app, "next", False)
    assert pixels(app, 1) == before
    pump(app, lambda: settled(app))
    assert app.live.sessions[1] is session and session._process.pid == pid
    assert app.live.active is None and pixels(app, 1) != before
    app.live.active = 1
    sent = record(session)
    app.live.send("next")
    assert any(command.startswith("step ") for command in sent)
    pump(app, lambda: not app.live.steps.get(session))
    assert app.state["index"] == [0, 1]
    dispatch(app, "previous")
    assert app.live.sessions[0] is session and pixels(app) == before


@pytest.mark.parametrize("mode", ["missing_id", "stopping", "error", "gap"])
def test_sessions_not_reclaimed(app_factory, engine, mode):
    app = app_factory(engine, session_id=None if mode == "missing_id" else "panel")
    pump(app, lambda: settled(app))
    session = app.live.sessions[0]
    if mode == "stopping":
        session.request_stop()
    elif mode == "error":
        session.state = "error"
    if mode == "gap":
        app.dispatch({"type": "start_at", "index": [0, 2]}, time.monotonic())
    else:
        dispatch(app, "next", False)
    assert app.live.sessions[0] is not session
    assert app.live.sessions[0]._process.pid != session._process.pid


@pytest.mark.parametrize(
    "action",
    [
        "next",
        "auto_next",
        "skip_all",
        "previous",
        "reverse",
        "replay",
        "reverse_normal",
        "loop",
        "close",
    ],
)
def test_entry_cue_navigation_real_process(app_factory, engine, action):
    app = app_factory(
        engine,
        start_at_slide_number=1 if action in ("previous", "reverse", "reverse_normal") else 0,
    )
    pump(app, lambda: settled(app))
    session = app.live.sessions[0]
    sent = record(session)
    if action in ("auto_next", "skip_all"):
        app.state["skip_all"] = action == "skip_all"
        app._slide()["auto_next"] = action == "auto_next"
        dispatch(app, "eof", False)
        app.state["skip_all"] = False
        pump(app, lambda: settled(app))
    elif action == "reverse_normal":
        dispatch(app, "reverse")
        dispatch(app, "next")
    elif action == "loop":
        app._slide()["loop"] = True
        dispatch(app, "iteration_end")
    else:
        dispatch(app, "quit" if action == "close" else action, wait=action != "close")
    assert sum(c.startswith("enter ") for c in sent) == (
        1 if action in ("next", "auto_next", "skip_all", "replay") else 0
    )


def test_first_actual_start_sends_cue_once(app_factory, engine):
    app = app_factory(engine)
    pump(app, lambda: settled(app))
    dispatch(app, "next", False)
    dispatch(app, "pause", False)
    pump(app, lambda: not app.state["preparing"])
    sent = record(app.live.sessions[0])
    assert not app.live.started_group
    dispatch(app, "pause")
    dispatch(app, "pause")
    dispatch(app, "pause")
    assert sum(c.startswith("enter ") for c in sent) == 1


def test_ten_common_starts_base_clip_live(app_factory, engine, tmp_path):
    import json

    app = app_factory(engine, video=True, start_paused=True)
    pump(app, lambda: not app.state["preparing"])
    session = app.live.sessions[0]
    pid = session._process.pid
    rows = []
    original_dispatch = app.dispatch
    original_accept = app._accept_update
    original_upload = app.uploader
    original_send = session.send
    current = None

    def observed_dispatch(event, now):
        if current is not None and event["type"] == "ready":
            current["barrier_released"] = time.perf_counter()
        return original_dispatch(event, now)

    def observed_accept(key, update, frames):
        before = frames.get(key, {}).get("frame_id")
        original_accept(key, update, frames)
        if (
            current is not None
            and "barrier_released" in current
            and key in ("base", "1")
            and frames.get(key, {}).get("frame_id") != before
        ):
            current.setdefault(key, time.perf_counter())

    def observed_upload(frame):
        lease = original_upload(frame)
        if (
            current is not None
            and "barrier_released" in current
            and (frame["width"], frame["height"]) == (160, 90)
        ):
            current.setdefault("live", time.perf_counter())
        return lease

    def observed_send(command):
        if current is not None and command.startswith("enter "):
            current["cue_sent"] = time.perf_counter()
        original_send(command)

    app.dispatch, app._accept_update, app.uploader, session.send = (
        observed_dispatch,
        observed_accept,
        observed_upload,
        observed_send,
    )
    for _ in range(10):
        current = {"transition_requested": time.perf_counter()}
        dispatch(app, "replay", False)
        pump(app, lambda row=current: all(key in row for key in ("base", "1", "live", "cue_sent")))
        pump(app, lambda: settled(app))
        assert session._process.pid == pid
        assert current["cue_sent"] >= current["barrier_released"] >= current["transition_requested"]
        assert all(current[key] >= current["barrier_released"] for key in ("base", "1", "live"))
        rows.append(current)
        current = None
    (tmp_path / "common-starts.json").write_text(json.dumps(rows), encoding="utf-8")
    assert len(rows) == 10 and not app.live.failed and not app.errors


def test_presentation_isolation_and_boundaries(app_factory, engine):
    import copy

    app = app_factory(engine)
    app.manifest["presentations"].append(copy.deepcopy(app.manifest["presentations"][0]))
    pump(app, lambda: settled(app))
    first = app.live.sessions[0]
    dispatch(app, "previous")
    assert app.live.sessions[0] is first
    for _ in range(4):
        dispatch(app, "next")
    assert app.state["index"] == [1, 0] and app.live.sessions[0] is not first


def test_three_mixed_workers_animate_retain_and_close(app_factory):
    layers = []
    for i, engine in enumerate(("ce-cairo", "ce-cairo", "manimgl")):
        layers.append(
            {
                "kind": "live",
                "engine": engine,
                "scene_file": str(
                    SCENES / ("checkpoint_ce.py" if engine == "ce-cairo" else "checkpoint_gl.py")
                ),
                "scene_name": "Panel",
                "session_id": str(i),
                "rect": [i / 3, 0, 1 / 3, 1],
            }
        )
    app = app_factory(layers=layers)
    pump(app, lambda: settled(app))
    sessions = list(app.live.sessions.values())
    assert len({s._process.pid for s in sessions}) == 3
    before = [pixels(app, i) for i in range(3)]
    for session in sessions:
        session.send("next")
    pump(app, lambda: all(pixels(app, i) != before[i] for i in range(3)))
    dispatch(app, "next")
    dispatch(app, "previous")
    assert list(app.live.sessions.values()) == sessions
    assert not any(history.degraded for history in app.live.histories.values())
    dispatch(app, "quit", False)
    pump(app, lambda: app.closed)
    assert all(not s.running and s._shm is None for s in sessions)


def test_file_first_deck_pool_shutdown(tmp_path, monkeypatch):
    import moderngl

    from manimcue.player.sources_av import close_pool

    monkeypatch.chdir(tmp_path)
    gl = moderngl.create_standalone_context()
    path = png(tmp_path / "base.png", (0, 0, 60))
    live = {
        "kind": "live",
        "engine": "ce-cairo",
        "scene_file": str(SCENES / "checkpoint_ce.py"),
        "scene_name": "Panel",
    }
    manifest = {
        "version": 1,
        "resolution": [64, 36],
        "presentations": [
            {
                "slides": [
                    {"kind": "image", "file": str(path)},
                    {"kind": "image", "file": str(path), "layers": [live]},
                ]
            }
        ],
    }
    app = App(manifest, {"show_info": False, "prefetch": False})
    try:
        pump(
            app,
            lambda: len(app.live_pool.workers) == 2 and all(w.ready for w in app.live_pool.workers),
        )
        assert not app.live.sessions and app.live_pool.engines == {"ce-cairo"}
    finally:
        dispatch(app, "quit", False)
        pump(app, lambda: app.closed)
        app.drop_all()
        app.after_render()
        close_pool()
        gl.release()


def test_live_gestures_change_uploaded_pixels_reset_and_sequence_barrier(app_factory):
    layer = {
        "kind": "live",
        "scene_file": str(SCENES / "live_gl.py"),
        "scene_name": "LiveGLThreeD",
        "rect": [0, 0, 1, 1],
    }
    app = app_factory(layers=[layer])
    pump(app, lambda: settled(app))
    baseline = pixels(app)
    app.live.active = 0
    app.live.send("view orbit .12 0")
    pump(app, lambda: pixels(app) != baseline)
    app.live.send("view reset")
    pump(app, lambda: pixels(app) == baseline)
    app.live.step("next", app.state["entry_id"])
    pump(app, lambda: not app.live.steps.get(app.live.sessions[0]))
    app.live.active = 0
    app.live.send("view zoom 1")
    app.live.step("next", app.state["entry_id"])
    pump(app, lambda: not app.live.steps.get(app.live.sessions.get(0)))
    assert not app.live.failed


def test_live_received_and_uploaded_throughput(app_factory):
    layer = {
        "kind": "live",
        "scene_file": str(SCENES / "live_gl.py"),
        "scene_name": "LiveGLMoveFiveSeconds",
        "rect": [0, 0, 1, 1],
    }
    app = app_factory(layers=[layer])
    pump(app, lambda: settled(app))
    session = app.live.sessions[0]
    received, uploaded = [], []
    original_read, original_upload = session.try_read_frame, app.uploader

    def read(**kwargs):
        frame = original_read(**kwargs)
        if frame:
            received.append(time.monotonic())
        return frame

    def counted(frame):
        lease = original_upload(frame)
        if (frame["width"], frame["height"]) == (320, 180):
            uploaded.append(time.monotonic())
        return lease

    session.try_read_frame, app.uploader = read, counted
    app.live.active = 0
    app.live.step("next", app.state["entry_id"])
    pump(app, lambda: uploaded and time.monotonic() - uploaded[0] > 4.5)
    start = uploaded[0]
    for samples in (received, uploaded):
        inside = [t for t in samples if start <= t <= start + 4]
        assert (len(inside) - 1) / 4 >= 0.8 * 60


def test_real_skip_all_exit_after_last_slide(tmp_path, monkeypatch):
    import json

    import moderngl
    from click.testing import CliRunner

    from manimcue.player import desktop
    from manimcue.slides.present import present

    monkeypatch.chdir(tmp_path)
    path = make_clip(tmp_path / "clip.mp4", 0.2)
    (tmp_path / "Deck.json").write_text(
        json.dumps(
            {
                "resolution": [64, 36],
                "slides": [{"file": str(path), "rev_file": str(path)} for _ in range(3)],
            }
        ),
        encoding="utf-8",
    )
    observed = set()

    def run(manifest, options):
        gl = moderngl.create_standalone_context()
        app = App(manifest, {**options, "show_info": False, "prefetch": False})
        try:
            deadline = time.monotonic() + 20
            while not app.closed and time.monotonic() < deadline:
                observed.add(tuple(app.state["index"]))
                app.tick(time.monotonic())
                app.after_render()
                time.sleep(0.002)
            assert app.closed and app.state["termination_achieved"]
            assert observed == {(0, 0), (0, 1), (0, 2)}
        finally:
            app.dispatch({"type": "quit"}, time.monotonic())
            pump(app, lambda: app.closed)
            app.drop_all()
            app.after_render()
            gl.release()
        return 0

    monkeypatch.setattr(desktop, "run_desktop", run)
    result = CliRunner().invoke(
        present, ["Deck", "--folder", str(tmp_path), "--skip-all", "--exit-after-last-slide"]
    )
    assert result.exit_code == 0, (result.output, result.exception)


@pytest.mark.parametrize(
    "scene,command,message",
    [("LiveGLBuildRaises", None, "boom from build"), ("LiveGLCueRaises", "next", "boom from cue")],
)
def test_worker_error_keeps_player_alive_releases_focus(app_factory, scene, command, message):
    layer = {"kind": "live", "scene_file": str(SCENES / "live_gl.py"), "scene_name": scene}
    app = app_factory(layers=[layer])
    if command:
        pump(app, lambda: settled(app))
        app.live.active = 0
        app.live.send(command)
    pump(app, lambda: bool(app.live.failed))
    assert message in str(app.live.failed) and app.live.active is None
    assert not app.state.get("closing")
    dispatch(app, "next", False)
    assert app.live.active is None


def test_nonpersistent_reentry_has_fresh_session_image_and_cleanup(app_factory):
    layer = {
        "kind": "live",
        "scene_file": str(SCENES / "live_gl.py"),
        "scene_name": "LiveGLCorners",
    }
    app = app_factory(layers=[layer])
    pump(app, lambda: settled(app))
    first = app.live.sessions[0]
    baseline = pixels(app)
    name = first._shm.name
    app.manifest["presentations"][0]["slides"][1]["layers"] = []
    dispatch(app, "next", False)
    dispatch(app, "previous")
    current = app.live.sessions[0]
    assert current is not first and current._shm.name != name
    assert pixels(app) == baseline
    pump(app, lambda: not first.running)
    assert first._shm is None and first._socket is None


def test_ready_and_repeat_input_consumed_without_queued_cue(app_factory):
    from manimcue.player.input import route

    layer = {
        "kind": "live",
        "scene_file": str(SCENES / "live_gl.py"),
        "scene_name": "LiveGLSlowBuild",
    }
    app = app_factory(layers=[layer])
    session = app.live.sessions[0]
    sent = record(session)
    app.live.active = 0
    app.live.send("next")
    pump(app, lambda: settled(app))
    assert not any(c.startswith("step ") for c in sent)
    state = {"active_live": "0"}
    event = {"type": "key", "key": "right_arrow"}
    assert not route({**event, "repeat": True}, state)
    assert not app.live.failed, app.live.failed
    app.live.active = 0
    effects = route(event, state)
    assert effects == [{"type": "cue", "direction": "next"}]
    app.live.step(effects[0]["direction"], app.state["entry_id"])
    assert sum(c.startswith("step ") for c in sent) == 1
    assert route({"type": "key", "key": "escape"}, state) == [{"type": "release_focus"}]


def test_preview_real_pixels_rates_reset_reverse_and_hidden(app_factory):
    app = app_factory(layers=[])
    path = app.manifest["presentations"][0]["slides"][0]["file"]
    clip = make_clip(Path(path).parent / "preview.mp4", 0.4)
    app.manifest["presentations"][0]["slides"][1]["layers"] = [
        {"kind": "video", "file": str(clip), "rate": 2, "rect": [0.5, 0, 0.5, 1]}
    ]
    app.set_info_visible(True)
    colors = set()

    def changed():
        frame = app.preview_frames.get("0", {})
        if frame.get("rgba"):
            colors.add(tuple(frame["rgba"][:3]))
        return any(r > 180 and g < 40 for r, g, b in colors) and any(
            g > 180 and r < 40 for r, g, b in colors
        )

    pump(app, changed)
    assert app.preview_sources["0"].media["rate"] == 2
    for _ in range(20):
        app._prepare_preview()
        assert len(app.preview_sources) == 2
        pump(app, lambda: bool(app.preview_frames))
    app.set_info_visible(False)
    assert not app.preview_sources
    pump(app, lambda: not app.retired_sources)
    app.set_info_visible(True)
    dispatch(app, "next")
    dispatch(app, "reverse")
    assert app.state["reverse"] and app.preview["index"] == [0, 0]


def test_broken_clip_thumbnail_does_not_block_other_sources(app_factory, tmp_path):
    broken = tmp_path / "broken.mp4"
    broken.write_bytes(b"not a video")
    thumbnail = png(tmp_path / "thumbnail.png", (255, 0, 255))
    good = make_clip(tmp_path / "good.mp4", 1)
    layers = [
        {"kind": "video", "file": str(broken), "thumbnail": str(thumbnail)},
        {"kind": "video", "file": str(good)},
    ]
    app = app_factory(layers=layers)
    pump(app, lambda: settled(app) and "0" in app.frames and "1" in app.frames)
    assert app.errors and app.live.started_group
    assert pixels(app) == bytes((255, 0, 255, 255)) * (32 * 18)
    assert app.sources["0"].media["kind"] == "image"


def test_three_file_sources_start_within_fifty_ms_and_pause(app_factory, tmp_path):
    paths = [make_clip(tmp_path / f"clip-{i}.mp4", 2) for i in range(2)]
    app = app_factory(
        video=True,
        layers=[{"kind": "video", "file": str(path)} for path in paths],
        start_paused=True,
    )
    pump(app, lambda: not app.state["preparing"])
    firsts = {}
    original = app._accept_update

    def accept(key, update, frames):
        old = frames.get(key, {}).get("frame_id")
        original(key, update, frames)
        if frames.get(key, {}).get("frame_id") != old:
            firsts.setdefault(key, time.perf_counter())

    app._accept_update = accept
    released = time.perf_counter()
    dispatch(app, "pause", False)
    pump(app, lambda: len(firsts) == 3)
    assert min(firsts.values()) >= released
    assert max(firsts.values()) - min(firsts.values()) <= 0.05
    dispatch(app, "pause")
    until = time.monotonic() + 0.1
    pump(app, lambda: time.monotonic() > until)
    frozen = {key: frame["frame_id"] for key, frame in app.frames.items()}
    until = time.monotonic() + 0.2
    pump(app, lambda: time.monotonic() > until)
    assert {key: frame["frame_id"] for key, frame in app.frames.items()} == frozen


def test_presenter_preparing_pause_timeout_and_focus(app_factory, engine):
    from manimcue.player.info import state_text

    app = app_factory(engine)
    app.live.active = 0
    session = app.live.sessions[0]
    sent = record(session)
    app.live.send("next")
    assert not sent
    text = state_text(app.presenter_snapshot(time.monotonic()))
    assert "przygotowanie" in text and "start zamówiony" in text and "fokus: live 1" in text
    dispatch(app, "pause", False)
    assert "start w pauzie" in state_text(app.presenter_snapshot(time.monotonic()))
    app.live.deadline = app.prepare_deadline = time.monotonic() - 1
    app.tick(time.monotonic())
    text = state_text(app.presenter_snapshot(time.monotonic()))
    assert "Timeout" in text and "fokus: slajdy" in text
    assert not any(c.startswith("enter ") for c in sent)


def test_retained_alpha_remixes_after_index_and_base_change(app_factory, engine, tmp_path):
    from array import array

    import moderngl
    from OpenGL import GL

    second = png(tmp_path / "second.png", (20, 40, 80))
    clip = {
        "kind": "image",
        "file": str(png(tmp_path / "small.png", (0, 0, 255))),
        "rect": [0, 0, 0.1, 0.1],
    }
    live = {
        "kind": "live",
        "engine": engine,
        "scene_file": str(
            SCENES / ("live_ce_extra.py" if engine == "ce-cairo" else "live_alpha.py")
        ),
        "scene_name": "EmptyAlpha",
        "session_id": "alpha",
        "background_opacity": 0.5,
    }
    app = app_factory(engine, layers=[live, clip])
    app.manifest["presentations"][0]["slides"][1].update(
        file=str(second), rev_file=str(second), layers=[clip, live]
    )
    pump(app, lambda: settled(app))
    session = app.live.sessions[0]
    retained = pixels(app)
    assert abs(retained[3] - 128) <= 1
    gl = app_factory.context
    target = gl.simple_framebuffer((320, 180), components=4)
    program = gl.program(
        vertex_shader="#version 330\nin vec2 position; out vec2 uv; void main(){gl_Position=vec4(position,0,1); uv=(position+1.)/2.;}",
        fragment_shader="#version 330\nuniform sampler2D image; in vec2 uv; out vec4 pixel; void main(){pixel=texture(image,uv);}",
    )
    vertices = gl.buffer(array("f", [-1, -1, 1, -1, -1, 1, -1, 1, 1, -1, 1, 1]).tobytes())
    vao = gl.vertex_array(program, [(vertices, "2f", "position")])

    def rendered():
        target.use()
        target.clear(0, 0, 0, 1)
        gl.enable(moderngl.BLEND)
        gl.blend_func = (
            moderngl.SRC_ALPHA,
            moderngl.ONE_MINUS_SRC_ALPHA,
            moderngl.ONE,
            moderngl.ONE_MINUS_SRC_ALPHA,
        )
        GL.glActiveTexture(GL.GL_TEXTURE0)
        for command in app.composition:
            if command["type"] != "image":
                continue
            x, y, w, h = command["box"]
            cx, cy, cw, ch = command["clip"]
            gl.viewport = (round(x), round(180 - y - h), round(w), round(h))
            gl.scissor = (round(cx), round(180 - cy - ch), round(cw), round(ch))
            GL.glBindTexture(GL.GL_TEXTURE_2D, command["texture"])
            vao.render(moderngl.TRIANGLES)
        gl.scissor = None
        rgba = target.read(components=4)
        offset = (90 * 320 + 160) * 4
        return tuple(rgba[offset : offset + 3])

    try:
        first = rendered()
        dispatch(app, "next", False)
        assert app.live.sessions[1] is session and pixels(app, 1) == retained
        pump(app, lambda: settled(app))
        actual = rendered()
        expected = tuple(
            round(a * 128 / 255 + b * 127 / 255) for a, b in zip((51, 102, 153), (20, 40, 80))
        )
        assert first != actual
        assert all(abs(a - b) <= 2 for a, b in zip(actual, expected))
        assert pixels(app, 1) == retained
    finally:
        vao.release()
        vertices.release()
        program.release()
        target.release()
