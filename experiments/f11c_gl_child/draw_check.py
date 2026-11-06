"""Kontrola samych dróg GL bez greenlet; nie zastępuje gate.py."""

import json
from pathlib import Path
import sys
from types import SimpleNamespace
from time import perf_counter

OUTPUT = Path(__file__).resolve().parents[2] / ".tmp" / "f11c-gl-child"
OUTPUT.mkdir(parents=True, exist_ok=True)
CONFIG = OUTPUT / "draw-config.yml"
CONFIG.write_text(json.dumps({"directories": {"cache": str(OUTPUT / "cache")}}),
                  encoding="utf-8", newline="\n")
sys.argv = [sys.argv[0], "--config_file", str(CONFIG)]

import numpy as np
from manimlib import BLUE, RED, Circle, Rectangle, Scene, Square
from adapter import ChildView, DrawBridge, FrameTexture, StepAdapter, WriterlessScene, release_wrappers


def main():
    host = Scene(camera_config=dict(resolution=(1280, 720), background_color="#203050"))
    owner = SimpleNamespace(steps=0, times=[])
    class OrdinaryChild(Scene):
        def tear_down(self):
            super().tear_down()
            self.teardown_called = True

    child = type("DrawChild", (StepAdapter, OrdinaryChild, WriterlessScene), {})(owner, host)
    assert not hasattr(child, "file_writer")
    child.tear_down()
    assert child.teardown_called
    child.update_frame(1 / 30)
    assert abs(child.time - 1 / 30) < 1e-10 and owner.steps == 1
    assert len(child.get_time_progression(0.73)) == 22
    child.add(Square(side_length=1, fill_color=RED, fill_opacity=1, stroke_width=0))
    child.add(*[Circle(radius=0.08, fill_color=BLUE, fill_opacity=1).move_to(
        [-5 + i * 0.5, 2, 0]) for i in range(19)])
    started = perf_counter()
    for _ in range(150):
        child.camera.capture(*child.render_groups)
        child.camera.ctx.finish()
    child_seconds = perf_counter() - started
    results = {}
    for route in ("gpu", "cpu", "vector"):
        # Tylko stan rysowania: nie tworzymy ani nie zastępujemy greenleta.
        view = ChildView.__new__(ChildView)
        view.host, view.child, view.route = host, child, route
        view.closed, view.costs, view.copies = False, [], []
        view.bridge = DrawBridge(view)
        texture = child.camera.fbo.color_attachments[0]
        if route == "cpu":
            texture = host.camera.ctx.texture(child.camera.fbo.size, 4)
        view.image = FrameTexture(texture)
        Rectangle.__init__(view, width=child.frame.get_width() / 2, height=4)
        host.add(view)
        host.camera.fbo.use()
        host.camera.capture(*host.render_groups)
        pixels = np.asarray(host.camera.get_image())
        assert pixels[360, 640, 0] > 180, (route, pixels[360, 640])
        assert np.max(np.abs(pixels[450, 450, :3].astype(int) - [32, 48, 80])) <= 4
        view.scale(0.7).shift(np.array([1, 1, 0]))
        host.camera.capture(*host.render_groups)
        pixels = np.asarray(host.camera.get_image())
        assert pixels[270, 730, 0] > 180, (route, pixels[270, 730])
        view.costs.clear()
        started = perf_counter()
        for _ in range(150):
            host.camera.capture(*host.render_groups)
        elapsed = perf_counter() - started
        results[route] = dict(status="PASS", host_seconds=elapsed,
                             draw_ms_mean=1000 * float(np.mean(view.costs)),
                             draw_ms_p95=1000 * float(np.percentile(view.costs, 95)))
        view.release_copies()
        release_wrappers(view.image)
        if route == "cpu":
            texture.release()
        host.remove(view)
    result = dict(renderer=host.camera.ctx.info["GL_RENDERER"], drawing=results,
                  child_only_seconds=child_seconds,
                  frames=150, resolution=[1280, 720], mobjects=20,
                  scope="static drawing only; no stepping, movie writer or lifecycle evidence")
    (OUTPUT / "draw-result.json").write_text(json.dumps(result, indent=2), encoding="utf-8", newline="\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
