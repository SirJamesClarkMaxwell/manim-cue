"""One slider controls two live scenes inside a three-slide deck.

    uv run manim-cue render examples/embed.py Embed
    uv run manim-cue render --GL examples/embed.py Embed
    uv run manim-cue present Embed

Output: slides/Embed.json and slide clips under slides/files/Embed/.
Each next_slide opens notes for the following slider movement.
"""

import numpy as np
from manimsceneview import ChildView

from manimcue.slides import Slide
from manimcue.slides.slide import MANIM

if MANIM:
    from manim import (
        BLUE,
        DOWN,
        PI,
        RED,
        RIGHT,
        UP,
        DecimalNumber,
        Dot,
        Group,
        NumberLine,
        Scene,
        Square,
        Text,
        ValueTracker,
        VMobject,
        always_redraw,
        linear,
    )
else:
    from manimlib import (
        BLUE,
        DOWN,
        PI,
        RED,
        RIGHT,
        UP,
        DecimalNumber,
        Dot,
        Group,
        NumberLine,
        Scene,
        Square,
        ValueTracker,
        VMobject,
        always_redraw,
        linear,
    )


class Wave(Scene):
    def construct(self):
        def curve():
            x = np.linspace(-5, 5, 160)
            k = self.host.k.get_value()
            return VMobject(color=RED).set_points_as_corners(
                np.column_stack((x, np.sin((1 + 2 * k) * x), np.zeros_like(x)))
            )

        self.add(always_redraw(curve))
        self.wait(60)


class Spinner(Scene):
    def construct(self):
        square = Square(side_length=3, color=BLUE, fill_opacity=0.5)
        square.add_updater(
            lambda mob: mob.become(
                Square(side_length=3, color=BLUE, fill_opacity=0.5).rotate(
                    PI * self.host.k.get_value()
                )
            )
        )
        self.add(square)
        self.wait(60)


class Embed(Slide):
    def construct(self):
        self.k = ValueTracker(0)
        line = NumberLine(x_range=[0, 1, 0.25]).set_width(6).shift(2.6 * DOWN)
        marker = Dot(color=RED)
        marker.add_updater(lambda mob: mob.move_to(line.n2p(self.k.get_value())))
        number = DecimalNumber(0, num_decimal_places=2, **({"mob_class": Text} if MANIM else {}))
        number.next_to(line, RIGHT)
        number.add_updater(lambda mob: mob.set_value(self.k.get_value()))
        views = Group(
            ChildView(self, Wave, height=2.8), ChildView(self, Spinner, height=2.8)
        ).arrange(RIGHT, buff=0.5)
        self.add(line, marker, number, views)
        self.next_slide(notes="One slider changes the wave frequency and the square angle.")
        self.wait(0.5)
        self.play(self.k.animate.set_value(0.75), run_time=1, rate_func=linear)
        self.wait(0.3)
        self.next_slide(notes="Move the slider back; both live scenes respond together.")
        self.play(self.k.animate.set_value(0.25), run_time=1, rate_func=linear)
        self.wait(0.3)
        self.next_slide(notes="The views are mobjects: move and scale them while changing k.")
        self.play(
            self.k.animate.set_value(1),
            views.animate.scale(0.8).shift(UP),
            run_time=1,
            rate_func=linear,
        )
        self.wait(0.3)
