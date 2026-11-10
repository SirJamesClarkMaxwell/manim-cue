import contextlib
import os
import random
import shutil
import sys
import tempfile
from collections.abc import Iterator
from pathlib import Path
from typing import Any, TypeVar

import pytest
from click.testing import CliRunner
from manim import (
    BLUE,
    DOWN,
    LEFT,
    ORIGIN,
    RIGHT,
    UP,
    Circle,
    Dot,
    FadeIn,
    FadeOut,
    GrowFromCenter,
    Scene,
    Square,
    Text,
    config,
    tempconfig,
)
from manim.renderer.opengl_renderer import OpenGLRenderer

from manimcue.slides.config import PresentationConfig
from manimcue.slides.defaults import FOLDER_PATH
from manimcue.slides.render import render
from manimcue.slides.slide.manim import Slide as CESlide
from manimcue.slides.slide.manimlib import Slide as GLSlide


class CEGLSlide(CESlide):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, renderer=OpenGLRenderer(), **kwargs)


SlideType = type[CESlide] | type[GLSlide] | type[CEGLSlide]
Slide = CESlide | GLSlide | CEGLSlide
SlideT = TypeVar("SlideT", bound=Slide)


@pytest.mark.parametrize(
    "renderer",
    [
        "--CE",
        "--GL",
        "--CE --renderer=opengl",
    ],
    ids=("CE", "GL", "CE(GL)"),
)
def test_render_basic_slide(
    renderer: str,
    slides_file: Path,
    presentation_config: PresentationConfig,
    manimgl_config: Path,
) -> None:
    runner = CliRunner()

    with runner.isolated_filesystem() as tmp_dir:
        shutil.copy(manimgl_config, tmp_dir)
        results = runner.invoke(
            render, [*renderer.split(" "), str(slides_file), "BasicSlide", "-ql"]
        )

        assert results.exit_code == 0, results

        local_slides_folder = (Path(tmp_dir) / "slides").resolve(strict=True)

        local_config_file = (local_slides_folder / "BasicSlide.json").resolve(
            strict=True
        )

        local_presentation_config = PresentationConfig.from_file(local_config_file)

        assert len(local_presentation_config.slides) == len(presentation_config.slides)

        assert (
            local_presentation_config.background_color
            == presentation_config.background_color
        )

        assert (
            local_presentation_config.background_color
            == presentation_config.background_color
        )

        assert local_presentation_config.resolution == presentation_config.resolution


@pytest.mark.parametrize(
    "renderer",
    [
        "--CE",
        "--GL",
        "--CE --renderer=opengl",
    ],
    ids=("CE", "GL", "CE(GL)"),
)
def test_render_failing_slide(
    renderer: str,
    slides_file: Path,
    manimgl_config: Path,
) -> None:
    runner = CliRunner()

    with runner.isolated_filesystem() as tmp_dir:
        shutil.copy(manimgl_config, tmp_dir)
        results = runner.invoke(
            render, [*renderer.split(" "), str(slides_file), "FailingSlide", "-ql"]
        )

        assert results.exit_code != 0, results


def test_clear_cache(
    slides_file: Path,
) -> None:
    runner = CliRunner()

    with runner.isolated_filesystem() as tmp_dir:
        local_media_folder = (
            Path(tmp_dir)
            / "media"
            / "videos"
            / slides_file.stem
            / "480p15"
            / "partial_movie_files"
            / "BasicSlide"
        )
        local_slides_folder = Path(tmp_dir) / "slides"

        assert not local_media_folder.exists()
        assert not local_slides_folder.exists()
        results = runner.invoke(render, [str(slides_file), "BasicSlide", "-ql"])

        assert results.exit_code == 0, results
        assert local_media_folder.is_dir() and list(local_media_folder.iterdir())
        assert local_slides_folder.exists()

        # CE 0.22 usunął --flush_cache; segmenty czyści manim cache clear.

        results = runner.invoke(
            render, [str(slides_file), "BasicSlide", "-ql", "--disable_caching"]
        )

        assert results.exit_code == 0, results
        assert local_media_folder.is_dir() and list(local_media_folder.iterdir())
        assert local_slides_folder.exists()


def test_ce_cache_limit_restored_and_segments_preserved(tmp_path: Path) -> None:
    class SeveralSlides(CESlide):
        def construct(self) -> None:
            dot = Dot()
            self.play(FadeIn(dot), run_time=0.2)
            self.next_slide()
            self.play(dot.animate.shift(RIGHT), run_time=0.2)
            self.next_slide()
            self.play(FadeOut(dot), run_time=0.2)

    with tempconfig(
        {
            "max_files_cached": 0,
            "media_dir": str(tmp_path / "media"),
            "quality": "low_quality",
        }
    ):
        scene = SeveralSlides(output_folder=tmp_path / "slides")
        assert config.max_files_cached == 0
        assert scene.renderer.file_writer.settings.max_files_cached == -1
        scene.render()
        assert config.max_files_cached == 0
        assert len(scene._partial_movie_files) == 3
        assert all(path.is_file() for path in scene._partial_movie_files)
        deck = PresentationConfig.from_file(tmp_path / "slides" / "SeveralSlides.json")
        assert len(deck.slides) == 3
        assert all(
            slide.file.is_file() and slide.rev_file.is_file() for slide in deck.slides
        )


def test_ce_cache_limit_restored_after_init_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail_init(self, *args: Any, **kwargs: Any) -> None:
        assert config.max_files_cached == -1
        raise RuntimeError("błąd konstruktora")

    monkeypatch.setattr(Scene, "__init__", fail_init)
    with tempconfig({"max_files_cached": 0}):
        with pytest.raises(RuntimeError, match="błąd konstruktora"):
            CESlide()
        assert config.max_files_cached == 0


@pytest.mark.parametrize("output_format", ["none", "png", "png-sequence"])
def test_ce_rejects_nonvideo_output(tmp_path: Path, output_format: str) -> None:
    with tempconfig(
        {
            "format": output_format,
            "max_files_cached": 0,
            "media_dir": str(tmp_path / "media"),
        }
    ):
        with pytest.raises(ValueError, match="Slide wymaga wyjścia wideo"):
            CESlide(output_folder=tmp_path / "slides")
        assert config.max_files_cached == 0
        assert not (tmp_path / "slides").exists()


def test_ce_opengl_rejects_live_preview_without_video(tmp_path: Path) -> None:
    with tempconfig(
        {
            "renderer": "opengl",
            "live_preview": True,
            "media_dir": str(tmp_path / "media"),
        }
    ):
        with pytest.raises(ValueError, match="Slide wymaga wyjścia wideo"):
            CESlide(output_folder=tmp_path / "slides")
        assert not (tmp_path / "slides").exists()


@pytest.mark.parametrize(
    "renderer",
    [
        "--CE",
        "--GL",
    ],
)
@pytest.mark.parametrize(
    ("klass", "skip_reversing"),
    [("BasicSlide", False), ("BasicSlideSkipReversing", True)],
)
def test_skip_reversing(
    renderer: str,
    slides_file: Path,
    manimgl_config: Path,
    klass: str,
    skip_reversing: bool,
) -> None:
    runner = CliRunner()

    with runner.isolated_filesystem() as tmp_dir:
        shutil.copy(manimgl_config, tmp_dir)
        results = runner.invoke(render, [renderer, str(slides_file), klass, "-ql"])

        assert results.exit_code == 0, results

        local_slides_folder = (Path(tmp_dir) / "slides").resolve(strict=True)

        local_config_file = (local_slides_folder / f"{klass}.json").resolve(strict=True)

        local_presentation_config = PresentationConfig.from_file(local_config_file)

        for slide in local_presentation_config.slides:
            if skip_reversing:
                assert slide.file == slide.rev_file
            else:
                assert slide.file != slide.rev_file


def init_slide(cls: type[SlideT]) -> SlideT:
    if issubclass(cls, CESlide):
        return cls()
    elif issubclass(cls, GLSlide):
        # Manimlib parses sys.argv on import, so we clear it temporarily.
        old_argv = sys.argv
        sys.argv = [__file__]
        from manimlib.config import parse_cli

        _args = parse_cli()
        sys.argv = old_argv
        return cls()

    raise ValueError(f"Unsupported class {cls}")


parametrize_base_cls = pytest.mark.parametrize(
    "base_cls", (CESlide, GLSlide, CEGLSlide), ids=("CE", "GL", "CE(GL)")
)


def assert_constructs(cls: SlideType) -> None:
    init_slide(cls).construct()


@contextlib.contextmanager
def tmp_cwd() -> Iterator[str]:
    cwd = os.getcwd()
    tmp_dir = tempfile.mkdtemp()

    os.chdir(tmp_dir)

    try:
        yield tmp_dir
    finally:
        os.chdir(cwd)


def assert_renders(cls: type[CESlide]) -> None:
    with tmp_cwd():
        init_slide(cls).render()


class TestSlide:
    def test_default_properties(self) -> None:
        @assert_constructs
        class _(CESlide):
            def construct(self) -> None:
                assert self._output_folder == FOLDER_PATH
                assert len(self._slides) == 0
                assert self._current_slide == 1
                assert self._start_animation == 0
                assert len(self._canvas) == 0
                assert self._wait_time_between_slides == 0.0

    @parametrize_base_cls
    def test_frame_height(self, base_cls: SlideType) -> None:
        @assert_constructs
        class _(base_cls):  # type: ignore
            def construct(self) -> None:
                assert self._frame_height > 0 and isinstance(self._frame_height, float)

    @parametrize_base_cls
    def test_frame_width(self, base_cls: SlideType) -> None:
        @assert_constructs
        class _(base_cls):  # type: ignore
            def construct(self) -> None:
                assert self._frame_width > 0 and isinstance(self._frame_width, float)

    @parametrize_base_cls
    def test_resolution(self, base_cls: SlideType) -> None:
        @assert_constructs
        class _(base_cls):  # type: ignore
            def construct(self) -> None:
                pw, ph = self._resolution
                assert isinstance(pw, int) and pw > 0
                assert isinstance(ph, int) and ph > 0

    @parametrize_base_cls
    def test_backround_color(self, base_cls: SlideType) -> None:
        @assert_constructs
        class _(base_cls):  # type: ignore
            def construct(self) -> None:
                assert self._background_color in ["#000000", "#000"]  # DEFAULT

    def test_multiple_animations_in_last_slide(self) -> None:
        @assert_renders
        class _(CESlide):
            """Check against solution for issue #161."""

            def construct(self) -> None:
                circle = Circle(color=BLUE)
                dot = Dot()

                self.play(GrowFromCenter(circle))
                self.play(FadeIn(dot))
                self.next_slide()

                self.play(dot.animate.move_to(RIGHT))
                self.play(dot.animate.move_to(UP))
                self.play(dot.animate.move_to(LEFT))
                self.play(dot.animate.move_to(DOWN))

    def test_split_reverse(self) -> None:
        @assert_renders
        class _(CESlide):
            max_duration_before_split_reverse = 3.0

            def construct(self) -> None:
                self.wait(2.0)
                for _ in range(3):
                    self.next_slide()
                    self.wait(10.0)

        @assert_renders
        class __(CESlide):
            max_duration_before_split_reverse = None

            def construct(self) -> None:
                self.wait(5.0)
                self.next_slide()
                self.wait(5.0)

    def test_file_too_long(self) -> None:
        @assert_renders
        class _(CESlide):
            """Check against solution for issue #123."""

            def construct(self) -> None:
                circle = Circle(radius=3, color=BLUE)
                dot = Dot()
                self.play(GrowFromCenter(circle), run_time=0.1)

                for _ in range(30):
                    direction = (random.random() - 0.5) * LEFT + (
                        random.random() - 0.5
                    ) * UP
                    self.play(dot.animate.move_to(direction), run_time=0.1)
                    self.play(dot.animate.move_to(ORIGIN), run_time=0.1)

    def test_loop(self) -> None:
        @assert_constructs
        class _(CESlide):
            def construct(self) -> None:
                text = Text("Some text")

                self.add(text)

                assert not self._base_slide_config.loop

                self.next_slide(loop=True)
                self.play(text.animate.scale(2))

                assert self._base_slide_config.loop

                self.next_slide(loop=False)

                assert not self._base_slide_config.loop

    def test_auto_next(self) -> None:
        @assert_constructs
        class _(CESlide):
            def construct(self) -> None:
                text = Text("Some text")

                self.add(text)

                assert not self._base_slide_config.auto_next

                self.next_slide(auto_next=True)
                self.play(text.animate.scale(2))

                assert self._base_slide_config.auto_next

                self.next_slide(auto_next=False)

                assert not self._base_slide_config.auto_next

    def test_loop_and_auto_next_succeeds(self) -> None:
        @assert_constructs
        class _(CESlide):
            def construct(self) -> None:
                text = Text("Some text")

                self.add(text)

                self.next_slide(loop=True, auto_next=True)
                self.play(text.animate.scale(2))

                self.next_slide()

    def test_playback_rate(self) -> None:
        @assert_constructs
        class _(CESlide):
            def construct(self) -> None:
                text = Text("Some text")

                self.add(text)

                assert self._base_slide_config.playback_rate == 1.0

                self.next_slide(playback_rate=2.0)
                self.play(text.animate.scale(2))

                assert self._base_slide_config.playback_rate == 2.0

    def test_reversed_playback_rate(self) -> None:
        @assert_constructs
        class _(CESlide):
            def construct(self) -> None:
                text = Text("Some text")

                self.add(text)

                assert self._base_slide_config.reversed_playback_rate == 1.0

                self.next_slide(reversed_playback_rate=2.0)
                self.play(text.animate.scale(2))

                assert self._base_slide_config.reversed_playback_rate == 2.0

    def test_notes(self) -> None:
        @assert_constructs
        class _(CESlide):
            def construct(self) -> None:
                text = Text("Some text")

                self.add(text)

                assert self._base_slide_config.notes == ""

                self.next_slide(notes="test")
                self.play(text.animate.scale(2))

                assert self._base_slide_config.notes == "test"

    def test_wipe(self) -> None:
        @assert_constructs
        class _(CESlide):
            def construct(self) -> None:
                text = Text("Some text")
                bye = Text("Bye")

                self.add(text)

                assert text in self.mobjects
                assert bye not in self.mobjects

                self.wipe([text], [bye])

                assert text not in self.mobjects
                assert bye in self.mobjects

    def test_zoom(self) -> None:
        @assert_constructs
        class _(CESlide):
            def construct(self) -> None:
                text = Text("Some text")
                bye = Text("Bye")

                self.add(text)

                assert text in self.mobjects
                assert bye not in self.mobjects

                self.zoom([text], [bye])

                assert text not in self.mobjects
                assert bye in self.mobjects

    def test_animation_count(self) -> None:
        @assert_constructs
        class _(CESlide):
            def construct(self) -> None:
                assert self._current_animation == 0
                circle = Circle(color=BLUE)
                dot = Dot()

                self.play(GrowFromCenter(circle))
                assert self._current_animation == 1
                self.play(FadeIn(dot))
                assert self._current_animation == 2

    def test_uncached_partial_files_are_not_reused(self) -> None:
        import av

        with tmp_cwd():
            for color, channel in ((BLUE, 2), ("#FF0000", 0)):

                class Uncached(CESlide):
                    def construct(self) -> None:
                        # Like ChildView: caching off only while animations play.
                        config.disable_caching = True
                        try:
                            self.play(FadeIn(Square(color=color, fill_opacity=1)))
                        finally:
                            config.disable_caching = False

                init_slide(Uncached).render()
                slides = PresentationConfig.from_file(Path("slides/Uncached.json"))
                with av.open(str(slides.slides[0].file)) as container:
                    *_, frame = container.decode(video=0)
                image = frame.to_ndarray(format="rgb24")
                center = image[image.shape[0] // 2, image.shape[1] // 2]
                assert center.argmax() == channel, center

    def test_gl_wait_counts_as_animation(self) -> None:
        @assert_constructs
        class _(GLSlide):
            def construct(self) -> None:
                assert self._current_animation == 0
                self.wait(0.1)
                assert self._current_animation == 1
                self.wait(0)
                assert self._current_animation == 1
                self.next_slide()
                self.wait_until(lambda: True, max_time=0.1)
                assert self._current_animation == 2

    def test_wait_time_between_slides(self) -> None:
        @assert_constructs
        class _(CESlide):
            def construct(self) -> None:
                self._wait_time_between_slides = 1.0
                assert self._current_animation == 0
                circle = Circle(color=BLUE)
                self.play(GrowFromCenter(circle))
                assert self._current_animation == 1
                self.next_slide()
                assert self._current_animation == 2  # self.wait = +1

    def test_wait_between_looping_slides(self) -> None:
        @assert_constructs
        class _(CESlide):
            def construct(self) -> None:
                self._wait_time_between_slides = 1.0
                self.wait_between_looping_slides = False
                circle = Circle(color=BLUE)
                self.play(GrowFromCenter(circle))
                assert self._current_animation == 1
                self.next_slide(loop=True)
                assert (
                    self._current_animation == 2
                )  # self.wait = +1, slide is not a loop yet
                self.play(FadeOut(circle))
                assert self._current_animation == 3
                self.next_slide()
                assert (
                    self._current_animation == 3
                )  # no extra wait, closing slide loops

    def test_next_slide(self) -> None:
        @assert_constructs
        class _(CESlide):
            def construct(self) -> None:
                assert self._current_slide == 1
                self.next_slide()
                assert self._current_slide == 1
                circle = Circle(color=BLUE)
                self.play(GrowFromCenter(circle))
                self.next_slide()
                assert self._current_slide == 2
                self.next_slide()
                assert self._current_slide == 2

    def test_next_slide_skip_animations(self) -> None:
        class Foo(CESlide):
            def construct(self) -> None:
                circle = Circle(color=BLUE)
                self.play(GrowFromCenter(circle))
                assert not self._base_slide_config.skip_animations
                self.next_slide(skip_animations=True)
                square = Square(color=BLUE)
                self.play(GrowFromCenter(square))
                assert self._base_slide_config.skip_animations
                self.next_slide()
                assert not self._base_slide_config.skip_animations
                self.play(GrowFromCenter(square))

        class Bar(CESlide):
            def construct(self) -> None:
                circle = Circle(color=BLUE)
                self.play(GrowFromCenter(circle))
                assert not self._base_slide_config.skip_animations
                self.next_slide(skip_animations=False)
                square = Square(color=BLUE)
                self.play(GrowFromCenter(square))
                assert not self._base_slide_config.skip_animations
                self.next_slide()
                assert not self._base_slide_config.skip_animations
                self.play(GrowFromCenter(square))

        class Baz(CESlide):
            def construct(self) -> None:
                circle = Circle(color=BLUE)
                self.play(GrowFromCenter(circle))
                assert not self._base_slide_config.skip_animations
                self.start_skip_animations()
                self.next_slide()
                square = Square(color=BLUE)
                self.play(GrowFromCenter(square))
                assert self._base_slide_config.skip_animations
                self.next_slide()
                assert self._base_slide_config.skip_animations
                self.play(GrowFromCenter(square))
                self.stop_skip_animations()

        with tmp_cwd() as tmp_dir:
            init_slide(Foo).render()
            init_slide(Bar).render()
            init_slide(Baz).render()

            slides_folder = Path(tmp_dir) / "slides"

            assert slides_folder.exists()

            slide_file = slides_folder / "Foo.json"

            config = PresentationConfig.from_file(slide_file)

            assert len(config.slides) == 2

            slide_file = slides_folder / "Bar.json"

            config = PresentationConfig.from_file(slide_file)

            assert len(config.slides) == 3

            slide_file = slides_folder / "Baz.json"

            config = PresentationConfig.from_file(slide_file)

            assert len(config.slides) == 1

    def test_next_slide_include_video(self) -> None:
        class Foo(CESlide):
            def construct(self) -> None:
                circle = Circle(color=BLUE)
                self.play(GrowFromCenter(circle))
                self.next_slide()
                square = Square(color=BLUE)
                self.play(GrowFromCenter(square))
                self.next_slide()
                self.wait(2)

        with tmp_cwd() as tmp_dir:
            init_slide(Foo).render()

            slides_folder = Path(tmp_dir) / "slides"

            assert slides_folder.exists()

            slide_file = slides_folder / "Foo.json"

            config = PresentationConfig.from_file(slide_file)

            assert len(config.slides) == 3

            class Bar(CESlide):
                def construct(self) -> None:
                    self.next_slide(src=config.slides[0].file)
                    self.wait(2)
                    self.next_slide()
                    self.wait(2)
                    self.next_slide()  # Dummy
                    self.next_slide(src=config.slides[1].file, loop=True)
                    self.next_slide()  # Dummy
                    self.wait(2)
                    self.next_slide(src=config.slides[2].file)

            init_slide(Bar).render()

            slide_file = slides_folder / "Bar.json"

            config = PresentationConfig.from_file(slide_file)

            assert len(config.slides) == 6
            assert config.slides[-3].loop

    def test_canvas(self) -> None:
        @assert_constructs
        class _(CESlide):
            def construct(self) -> None:
                text = Text("Some text")
                bye = Text("Bye")

                assert len(self.canvas) == 0

                self.add(text)

                assert len(self.canvas) == 0

                self.add_to_canvas(text=text)

                assert len(self.canvas) == 1

                self.add(bye)

                assert len(self.canvas) == 1

                assert text not in self.mobjects_without_canvas
                assert bye in self.mobjects_without_canvas

                self.remove(text)

                assert len(self.canvas) == 1

                self.add_to_canvas(bye=bye)

                assert len(self.canvas) == 2

                self.remove_from_canvas("text", "bye")

                assert len(self.canvas) == 0

                with pytest.raises(KeyError):
                    self.remove_from_canvas("text")

@pytest.mark.parametrize("duration", [0, 0.4, "until"])
@pytest.mark.parametrize("start", [None, 1, 2])
def test_gl_wait_segments(duration, start):
    import av
    from manimlib import RIGHT as GLRIGHT
    from manimlib import Dot as GLDot
    from manimlib import linear as gl_linear

    class WaitSegments(GLSlide):
        def construct(self):
            dot = GLDot()
            self.add(dot)
            self.play(dot.animate.shift(GLRIGHT), run_time=0.4, rate_func=gl_linear)
            if duration == "until":
                self.wait_until(lambda: True, max_time=0.4)
            else:
                self.wait(duration)
            self.next_slide()
            self.play(dot.animate.shift(GLRIGHT), run_time=0.4, rate_func=gl_linear)

    with tmp_cwd():
        WaitSegments(camera_config={"resolution": (320, 180), "fps": 10},
                     file_writer_config={"write_to_movie": True, "quiet": True},
                     start_at_animation_number=start).run()
        config = PresentationConfig.from_file(Path("slides/WaitSegments.json"))
        counts = []
        for slide in config.slides:
            with av.open(str(slide.file)) as container:
                counts.append(sum(1 for _ in container.decode(video=0)))
        wait_frames = 1 if duration == "until" else round(duration * 10)
        first = (4 if start is None else 0) + (wait_frames if start != 2 else 0)
        assert counts == ([first] if first else []) + [4], counts


def test_gl_skipped_wait_and_play_do_not_count():
    from manimlib import RIGHT as GLRIGHT
    from manimlib import Dot as GLDot

    scene = GLSlide(skip_animations=True)
    dot = GLDot()
    scene.add(dot)
    scene.play(dot.animate.shift(GLRIGHT), run_time=0.1)
    scene.wait(0)
    scene.wait(0.1)
    scene.wait_until(lambda: True, max_time=0.1)
    assert scene._current_animation == 0
    assert scene.num_plays == 4

@pytest.mark.parametrize("renderer", ["--CE", "--GL"])
def test_embed_example(renderer, manimgl_config):
    from itertools import pairwise

    import av
    import numpy as np

    scene_file = Path(__file__).resolve().parents[2] / "examples" / "embed.py"
    runner = CliRunner()
    with runner.isolated_filesystem() as directory:
        shutil.copy(manimgl_config, directory)
        result = runner.invoke(render, [renderer, str(scene_file), "Embed", "-ql"])
        assert result.exit_code == 0, result.output
        deck = PresentationConfig.from_file(Path("slides/Embed.json"))
        assert len(deck.slides) == 3
        assert [slide.notes for slide in deck.slides] == [
            "One slider changes the wave frequency and the square angle.",
            "Move the slider back; both live scenes respond together.",
            "The views are mobjects: move and scale them while changing k.",
        ]
        clips = []
        for slide in deck.slides:
            with av.open(str(slide.file)) as container:
                clips.append([frame.to_ndarray(format="rgb24") for frame in container.decode(video=0)])
        assert all(clips)
        height, width = clips[0][0].shape[:2]
        region = np.s_[round(height * 0.15):round(height * 0.7),
                       round(width * 0.1):round(width * 0.9)]
        changes = [float(np.abs(frames[0][region].astype(float) - frames[-1][region]).mean())
                   for frames in clips]
        assert min(changes) > 0.1, changes
        boundaries = [float(np.abs(a[-1].astype(float) - b[0]).mean())
                      for a, b in pairwise(clips)]
        assert max(boundaries) < 1, boundaries
        print(f"{renderer}: slides={len(clips)}, frames={[len(c) for c in clips]}, "
              f"changes={changes}, boundaries={boundaries}")
