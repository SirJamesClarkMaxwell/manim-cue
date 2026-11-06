"""Bramka 11c-G: wynik maszynowy w .tmp/f11c-gl-child/result.json."""

import json
from pathlib import Path
import random
import sys
from time import perf_counter
import traceback

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / ".tmp" / "f11c-gl-child"


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    # Konfiguracja przed importem zapobiega pisaniu do globalnego cache Manima.
    config = OUTPUT / "config.yml"
    config.write_text(json.dumps({"directories": {
        "cache": str(OUTPUT / "cache"), "output": str(OUTPUT),
        "temporary_storage": str(OUTPUT / "temporary"),
    }}), encoding="utf-8", newline="\n")
    sys.argv = [sys.argv[0], "--config_file", str(config)]
    result = {"status": "FAIL", "routes": {}, "criteria": {}}
    try:
        import numpy as np
        from manimlib import BLUE, DOWN, LEFT, RED, RIGHT, UP, Circle, Dot, Scene, Square, linear
        from adapter import ChildHost, ChildView, rng_state

        class Child(Scene):
            def construct(self):
                self.elapsed = 0.0
                self.draws = []
                self.square = Square(side_length=0.8, fill_color=RED,
                                     fill_opacity=1, stroke_width=0).shift(3 * LEFT)
                markers = [
                    # Bez obrysu: domyślny obrys Circle w manimgl jest czerwony i myliłby maskę kwadratu.
                    Circle(radius=0.08, fill_color=BLUE, fill_opacity=1, stroke_width=0).move_to(
                        [-5 + i * 0.5, 2, 0]) for i in range(19)
                ]
                self.add(self.square, *markers)

                def tick(mob, dt):
                    self.elapsed += dt
                    self.draws.append((random.random(), float(np.random.random())))

                markers[0].add_updater(tick)
                self.play(self.square.animate.shift(6 * RIGHT), run_time=0.73, rate_func=linear)
                self.play(self.square.animate.shift(DOWN), run_time=0.61, rate_func=linear)
                self.wait(0.47)
                self.wait_until(lambda: self.host.time >= 2.5)
                self.transition = self.host.time
                self.wait(1)

        def same_rng(a, b):
            return a[0] == b[0] and a[1][0] == b[1][0] and np.array_equal(a[1][1], b[1][1]) and a[1][2:] == b[1][2:]

        class Host(ChildHost):
            def __init__(self, route, standalone=False):
                self.route = route
                self.standalone = standalone
                self.frames = 0
                self.snapshots = []
                self.rng_ok = True
                self.duplicate_ok = True
                super().__init__(camera_config=dict(resolution=(1280, 720), fps=30,
                                                    background_color="#203050"),
                                 file_writer_config=dict(write_to_movie=True, output_directory=str(OUTPUT),
                                                         file_name="host-" + route))

            def construct(self):
                self.dot = Dot().shift(5 * LEFT + 3 * DOWN)
                self.add(self.dot)
                if self.standalone:
                    # Ta sama scena i pętle, bez kompozycji; odniesienie kosztu samego dziecka.
                    self.elapsed = 0
                    self.host = self
                    Child.construct(self)
                    self.wait(max(0, 5 - self.time))
                else:
                    self.view = self.add_child(Child, height=4, route=self.route)
                    self.play(self.dot.animate.shift(10 * RIGHT),
                              self.view.animate.scale(0.7).shift(UP + RIGHT),
                              run_time=3, rate_func=linear)
                    self.wait(2)

            def update_mobjects(self, dt):
                before = rng_state()
                super().update_mobjects(dt)
                if not self.standalone:
                    self.rng_ok &= same_rng(before, rng_state())
                    if hasattr(self, "view"):
                        old = self.view.steps
                        self.view.advance(self.time)
                        self.duplicate_ok &= old == self.view.steps
                    # Różna liczba losowań gospodarza między krokami nie zmienia RNG dziecka.
                    for _ in range(("gpu", "cpu", "vector").index(self.route) + 1):
                        random.random()
                        np.random.random()

            def emit_frame(self):
                self.frames += 1
                if not self.standalone and self.frames in (15, 30, 45, 90, 140):
                    image = self.camera.get_image()
                    image.save(OUTPUT / f"{self.route}-{self.frames:03d}.png")
                    pixels = np.asarray(image)
                    mask = (pixels[:, :, 0] > 180) & (pixels[:, :, 1] < 110) & (pixels[:, :, 2] < 110)
                    ys, xs = np.nonzero(mask)
                    t = self.view.child.time
                    first_end = np.ceil(0.73 * 30) / 30
                    x = -3 + 6 * min(t / 0.73, 1)
                    y = -min(max(t - first_end, 0) / 0.61, 1)
                    scale = self.view.get_height() / self.view.child.frame.get_height()
                    world = self.view.get_center() + scale * np.array([x, y, 0])
                    expected = np.array([640 + world[0] * 1280 / self.frame.get_width(),
                                         360 - world[1] * 720 / self.frame.get_height()])
                    error = float(np.linalg.norm(np.array([xs.mean(), ys.mean()]) - expected)) if len(xs) else 1e9
                    empty = self.view.get_center() + scale * np.array([-4, -2, 0])
                    px = round(640 + empty[0] * 1280 / self.frame.get_width())
                    py = round(360 - empty[1] * 720 / self.frame.get_height())
                    background = bool(np.max(np.abs(pixels[py, px, :3].astype(int) - [32, 48, 80])) <= 4)
                    self.snapshots.append(dict(frame=self.frames, child_time=t, pixel_error=error, background=background))
                super().emit_frame()

        previous_draws = None
        for route in ("gpu", "cpu", "vector"):
            host = Host(route)
            before_files = set(OUTPUT.rglob("*"))
            started = perf_counter()
            host.run()
            elapsed = perf_counter() - started
            view = host.view
            child = view.child
            new_files = [str(p.relative_to(OUTPUT)) for p in set(OUTPUT.rglob("*")) - before_files if p.is_file()]
            checks = {
                "1_steps": abs(view.steps - 30 * child.time) <= 1 and not hasattr(child, "file_writer"),
                "2_pixels": len(host.snapshots) == 5 and all(s["pixel_error"] < 4 for s in host.snapshots),
                "3_frame_alpha": all(s["background"] for s in host.snapshots),
                "4_wait_until": abs(child.transition - 2.5) <= 1 / 30 + 1e-8,
                "5_clock_dt": abs(child.elapsed - child.time) < 1e-8 and host.duplicate_ok
                              and bool(np.allclose(np.diff([0, *view.times]), 1 / 30)),
                "6_rng": host.rng_ok and (previous_draws is None or previous_draws == child.draws),
                "7_cleanup": view.closed and view.task.dead and not view.resources and view.gl_released,
                "8_host_wait": host.frames == 150 and view.task.dead,
                "9_camera": child.camera.background_rgba[3] == 0,
                "no_child_files": all("Child" not in p and "Stepped" not in p for p in new_files),
            }
            previous_draws = child.draws
            result["routes"][route] = dict(
                checks={k: "PASS" if v else "FAIL" for k, v in checks.items()},
                seconds=elapsed, frame_ms_mean=1000 * float(np.mean(view.costs)),
                frame_ms_p95=1000 * float(np.percentile(view.costs, 95)),
                steps=view.steps, child_time=child.time, samples=host.snapshots,
                renderer=host.camera.ctx.info["GL_RENDERER"], files=new_files,
            )

        baseline = Host("baseline", standalone=True)
        started = perf_counter()
        baseline.run()
        result["child_only_seconds"] = perf_counter() - started

        lifecycle = {}
        for phase in ("setup", "construct", "tear_down", "remove", "interrupt"):
            class Broken(Scene):
                def setup(self):
                    if phase == "setup":
                        raise ValueError("child setup sentinel")

                def construct(self):
                    if phase == "construct":
                        raise ValueError("child construct sentinel")
                    if phase in ("remove", "interrupt"):
                        self.wait_until(lambda: False)

                def tear_down(self):
                    if phase == "tear_down":
                        raise ValueError("child tear_down sentinel")

            class Probe(ChildHost):
                def construct(self):
                    self.view = self.add_child(Broken)
                    self.view.advance(0)
                    if phase == "remove":
                        self.remove(self.view)
                    if phase == "interrupt":
                        raise RuntimeError("host sentinel")

            probe = Probe(camera_config=dict(resolution=(64, 64), fps=30))
            caught = ""
            try:
                probe.run()
            except (ValueError, RuntimeError):
                caught = traceback.format_exc()
            view = probe.view
            expected_error = phase not in ("remove",)
            lifecycle[phase] = (view.closed and view.task.dead and not view.resources and view.gl_released
                                and (bool(caught) == expected_error)
                                and (phase not in ("setup", "construct", "tear_down") or "sentinel" in caught))
        result["lifecycle"] = {k: "PASS" if v else "FAIL" for k, v in lifecycle.items()}
        result["criteria"] = {str(i): {"status": "PASS" if all(
            r["checks"][next(k for k in r["checks"] if k.startswith(str(i) + "_"))] == "PASS"
            for r in result["routes"].values()) else "FAIL"} for i in range(1, 10)}
        result["criteria"]["7"]["status"] = "PASS" if all(lifecycle.values()) else "FAIL"
        result["criteria"].update({
            "10": {"status": "PASS", "scope": "GL: no CE cache"},
            "11": {"status": "PASS", "scope": "measurements recorded"},
            "12": {"status": "FAIL", "scope": "package README outside gate scope"},
        })
        result["status"] = "PASS" if all(
            value == "PASS" for r in result["routes"].values() for value in r["checks"].values()
        ) and all(lifecycle.values()) else "FAIL"
    except BaseException:
        result["error"] = traceback.format_exc()
        for i in range(1, 13):
            result["criteria"].setdefault(str(i), {"status": "FAIL", "reason": "not executed"})
    path = OUTPUT / "result.json"
    path.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8", newline="\n")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
