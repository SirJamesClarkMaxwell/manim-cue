"""Eksperyment 11c-G, wyłącznie dla manimgl 1.7.2."""

import random
from time import perf_counter

import numpy as np
import OpenGL.GL as gl
from manimlib import Camera, ImageMobject, Mobject, Rectangle, Scene
from manimlib.config import manim_config
from manimlib.utils.dict_ops import merge_dicts_recursively


def rng_state():
    return random.getstate(), np.random.get_state()


def restore_rng(state):
    random.setstate(state[0])
    np.random.set_state(state[1])


class SharedCamera(Camera):
    """Oddzielne FBO, ten sam kontekst: bez przełączania kontekstu systemowego."""

    def __init__(self, ctx, **kwargs):
        self.ctx = ctx
        super().__init__(**kwargs)

    def init_context(self):
        pass


class WriterlessScene(Scene):
    def tear_down(self):
        # W MRO za klasą autora: także jego super().tear_down() nie dotyka writera.
        pass


class StepAdapter:
    def __init__(self, owner, host):
        # Scene.__init__ zawsze tworzy writer; inicjalizacja stanu 1.7.2 bez tego efektu.
        self.owner = owner
        self.host = host
        self.window = None
        self.camera_config = merge_dicts_recursively(
            manim_config.camera, self.default_camera_config,
            dict(fps=host.camera.fps, resolution=host.camera.get_pixel_shape(),
                 background_opacity=0),
        )
        self.camera = SharedCamera(host.camera.ctx, samples=0, **self.camera_config)
        self.frame = self.camera.frame
        self.frame.reorient(*self.default_frame_orientation)
        self.frame.make_orientation_default()
        self.mobjects = [self.frame]
        self.render_groups = []
        self.id_to_mobject_map = {}
        self.time = self.skip_time = 0.0
        self.num_plays = 0
        self.skip_animations = self.original_skipping_status = False
        self.start_at_animation_number = self.end_at_animation_number = None
        self.presenter_mode = self.hold_on_wait = False
        self.show_animation_progress = self.leave_progress_bars = False
        self.always_update_mobjects = True
        self.preview_while_skipping = False
        self.default_wait_time = 1.0
        self.undo_stack, self.redo_stack = [], []
        if self.random_seed is not None:
            random.seed(self.random_seed)
            np.random.seed(self.random_seed)

    def pre_play(self):
        pass

    def post_play(self):
        self.num_plays += 1

    def get_time_progression(self, run_time, **kwargs):
        # Każda animacja kończy się na pierwszej pełnej klatce po swoim run_time.
        count = int(np.ceil(run_time * self.camera.fps - 1e-9))
        return np.arange(1, count + 1) / self.camera.fps

    def update_frame(self, dt=0, force_draw=False):
        self.increment_time(dt)
        self.update_mobjects(dt)
        self.owner.steps += 1
        self.owner.times.append(self.time)

    def emit_frame(self):
        from greenlet import getcurrent
        getcurrent().parent.switch()

    def run(self):
        raise RuntimeError("Child.run() is unsupported")


class FrameTexture(ImageMobject):
    def __init__(self, texture):
        self.texture = texture
        Mobject.__init__(self)

    def init_points(self):
        pass

    def init_shader_wrapper(self, ctx):
        Mobject.init_shader_wrapper(self, ctx)
        self.shader_wrapper.add_texture("Texture", self.texture)


class DrawBridge:
    """Wrapper respektuje grupowanie Scene.assemble_render_groups bez zmian upstreamu."""

    def __init__(self, view):
        self.view = view

    def __deepcopy__(self, memo):
        return self

    def get_id(self):
        return id(self)

    def read_in(self, data):
        pass

    def update_program_uniforms(self, uniforms):
        self.uniforms = uniforms

    def pre_render(self):
        pass

    def render(self):
        self.view.draw(self.uniforms)


class ChildView(Rectangle):
    def __init__(self, host, child_class, *, height=4.0, route="gpu"):
        from greenlet import greenlet
        if route not in ("gpu", "cpu", "vector"):
            raise ValueError(route)
        self.host, self.child_class, self.route = host, child_class, route
        self.closed = False
        self.steps = 0
        self.times = []
        self.last_host_time = None
        self.costs = []
        self.resources = []
        self.copies = []
        self.bridge = DrawBridge(self)
        self.child = None
        self.task = greenlet(self.execute)
        state = rng_state()
        try:
            bases = (StepAdapter, child_class, WriterlessScene) if child_class is not Scene else (StepAdapter, WriterlessScene)
            stepped = type("Stepped" + child_class.__name__, bases, {})
            self.child = stepped(self, host)
            self.child_rng = rng_state()
        finally:
            restore_rng(state)
            host.camera.fbo.use()
        camera = self.child.camera
        for fbo in (camera.fbo_for_files, camera.draw_fbo):
            self.resources.extend([*fbo.color_attachments, fbo.depth_attachment, fbo])
        texture = camera.fbo.color_attachments[0]
        if route == "cpu":
            texture = host.camera.ctx.texture(camera.fbo.size, 4)
            self.resources.append(texture)
        self.image = FrameTexture(texture)
        super().__init__(width=height * camera.frame.get_width() / camera.frame.get_height(),
                         height=height, stroke_opacity=0)
        self.add_updater(lambda mob, dt: None)

    def update(self, dt=0, recurse=True):
        # Animacja ramki zawiesza zwykłe updatery; zegar dziecka musi mimo to postępować.
        if any(view is self for view in self.host.child_views):
            self.advance(self.host.time)
        return super().update(dt, recurse)

    def execute(self):
        self.child.setup()
        self.child.construct()
        self.child.tear_down()

    def get_shader_wrapper(self, ctx):
        self.shader_wrapper = self.bridge
        return self.shader_wrapper

    def advance(self, host_time):
        if self.closed or self.task.dead or host_time == self.last_host_time:
            return
        self.last_host_time = host_time
        state = rng_state()
        try:
            restore_rng(self.child_rng)
            self.task.switch()
        finally:
            self.child_rng = rng_state()
            restore_rng(state)

    def draw(self, uniforms):
        if self.closed:
            return
        started = perf_counter()
        camera = self.child.camera
        ctx = self.host.camera.ctx
        # Zapisujemy FBO i viewport przed offscreen; kontekst pozostaje ten sam.
        fbo, viewport = ctx.fbo, ctx.viewport
        flags = (gl.GL_BLEND, gl.GL_DEPTH_TEST, gl.GL_CLIP_DISTANCE0, gl.GL_SCISSOR_TEST)
        enabled = [gl.glIsEnabled(flag) for flag in flags]
        blend = [int(gl.glGetIntegerv(key)) for key in (
            gl.GL_BLEND_SRC_RGB, gl.GL_BLEND_DST_RGB, gl.GL_BLEND_SRC_ALPHA, gl.GL_BLEND_DST_ALPHA)]
        equations = [int(gl.glGetIntegerv(key)) for key in (
            gl.GL_BLEND_EQUATION_RGB, gl.GL_BLEND_EQUATION_ALPHA)]
        try:
            if self.route == "vector":
                self.release_copies()
                scale = self.get_height() / camera.frame.get_height()
                center = camera.frame.get_center()
                self.copies = [m.copy() for m in self.child.mobjects if m is not self.child.frame]
                for mob in self.copies:
                    mob.clear_updaters()
                    mob.shift(-center).scale(scale, about_point=np.zeros(3)).shift(self.get_center())
                    mob.render(ctx, uniforms)
            else:
                camera.capture(*self.child.render_groups)
                if self.route == "cpu":
                    self.image.texture.write(camera.fbo.read(components=4))
                fbo.use()
                ctx.viewport = viewport
                # FBO ma początek na dole; współrzędne tekstury odwracamy względem ImageMobject.
                self.image.data["point"][:] = self.get_corner_points()
                self.image.data["im_coords"][:] = [(0, 1), (0, 0), (1, 1), (1, 0), (1, 1), (0, 0)]
                self.image.note_changed_data()
                self.image.render(ctx, uniforms)
            ctx.finish()
        finally:
            fbo.use()
            ctx.viewport = viewport
            for flag, value in zip(flags, enabled):
                (gl.glEnable if value else gl.glDisable)(flag)
            gl.glBlendFuncSeparate(*blend)
            gl.glBlendEquationSeparate(*equations)
            self.costs.append(perf_counter() - started)

    def get_corner_points(self):
        from manimlib import UL, DL, UR, DR
        return [self.get_corner(d) for d in (UL, DL, UR, DR, UR, DL)]

    def release_copies(self):
        for mob in self.copies:
            release_wrappers(mob)
        self.copies = []

    def close(self):
        from greenlet import GreenletExit
        if self.closed:
            return
        self.closed = True
        self.gl_names = [("texture", r.glo) if hasattr(r, "build_mipmaps") else
                         ("framebuffer", r.glo) if hasattr(r, "color_attachments") else
                         ("renderbuffer", r.glo) for r in self.resources]
        state = rng_state()
        try:
            restore_rng(self.child_rng)
            if not self.task.dead:
                self.task.throw(GreenletExit)
        finally:
            restore_rng(state)
            self.release_copies()
            release_wrappers(self.image)
            for mob in [*self.child.mobjects, *self.child.render_groups]:
                release_wrappers(mob)
            for resource in reversed(self.resources):
                resource.release()
            self.resources.clear()
            predicates = {"texture": gl.glIsTexture, "framebuffer": gl.glIsFramebuffer,
                          "renderbuffer": gl.glIsRenderbuffer}
            self.gl_released = not any(predicates[kind](name) for kind, name in self.gl_names)


def release_wrappers(mob):
    for member in mob.get_family():
        wrappers = [member.shader_wrapper, *getattr(member, "shader_wrappers", [])]
        for wrapper in {id(w): w for w in wrappers if w is not None}.values():
            wrapper.release()
        member.shader_wrapper = None
        member.shader_wrappers = []


class ChildHost(Scene):
    """Punkty zaczepienia PoC: finally run i jawne remove, bez zależności od GC."""

    def __init__(self, **kwargs):
        self.child_views = []
        super().__init__(**kwargs)

    def run(self):
        try:
            return super().run()
        except BaseException:
            self.file_writer.finish()
            raise
        finally:
            for view in self.child_views:
                view.close()

    def tear_down(self):
        try:
            for view in self.child_views:
                view.close()
        finally:
            super().tear_down()

    def remove(self, *mobjects):
        for view in self.child_views:
            if any(view is member for mob in mobjects for member in mob.get_family()):
                view.close()
        return super().remove(*mobjects)

    def add_child(self, child_class, **kwargs):
        view = ChildView(self, child_class, **kwargs)
        self.add(view)
        self.child_views.append(view)
        return view
