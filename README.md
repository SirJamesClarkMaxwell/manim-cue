# manim-cue

Live Manim scenes and composited video/image layers in slide presentations, created by
[SirJamesClarkMaxwell](https://github.com/SirJamesClarkMaxwell).

manim-cue is built on [manim-slides 5.7.0](https://github.com/jeertmans/manim-slides)
by Jérome Eertmans, which inspired the project and provided its initial code (see
[Author, credits and license](#author-credits-and-license)). Render slides with Manim CE 0.22
or manimgl, then present them with notes, an animated next-slide preview and interactive
live panels.

manim-cue comes with **[manim-sceneview](https://github.com/SirJamesClarkMaxwell/manim-sceneview)**,
a separate package by the same author that turns Manim scenes into mobjects: `SceneView` plays
a rendered video inside a scene, `ChildView` runs another scene live inside it. Installing
manim-cue installs manim-sceneview as well; manim-sceneview also works on its own in any Manim
project.

## Install

You need [uv](https://docs.astral.sh/uv/getting-started/installation/) and git. This installs the
`manim-cue` command together with Python 3.13, Manim CE 0.22, manimgl 1.7 and manim-sceneview:

```bash
uv tool install --python 3.13 git+https://github.com/SirJamesClarkMaxwell/manim-cue@v0.1.0
manim-cue --help
```

That is the 0.1.0 release. For the current development state on `main` instead, drop the
`@v0.1.0`: `uv tool install --python 3.13 git+https://github.com/SirJamesClarkMaxwell/manim-cue`
(update it later with `uv tool upgrade manim-cue`). Without uv, install into a Python 3.13
virtual environment with `pip install git+https://github.com/SirJamesClarkMaxwell/manim-cue@v0.1.0`.

Requirements:

- Python ≥ 3.13 and an OpenGL 3.3 driver for the player and manimgl live panels; CE Cairo
  live panels do not need OpenGL.
- ffmpeg on PATH for manimgl rendering (`render --GL`).
- A LaTeX installation for scenes that use `Tex` or `MathTex`.
- On Linux, Manim CE also needs the Cairo/Pango development packages
  (e.g. `sudo apt install build-essential pkg-config libcairo2-dev libpango1.0-dev`).

Tested with CPython 3.13 on Windows 11. Other systems and newer Python versions are untested.

## Quick start

Save this as `hello.py`:

```python
from manim import Circle, GrowFromCenter, Square, Transform
from manimcue.slides import Slide


class Hello(Slide):
    def construct(self):
        circle = Circle()
        self.play(GrowFromCenter(circle))
        self.next_slide(notes="The circle becomes a **square**.")
        self.play(Transform(circle, Square()))
```

Render it, then present it:

```bash
manim-cue render hello.py Hello
manim-cue present Hello
```

Right/Left change slides and Q quits (all keys are listed under [Presenting](#presenting)).
Each `self.next_slide()` starts a new slide; `notes` appear in the presenter's Info window.
Rendered decks go into `slides/`.

For manimgl, import from `manimlib` instead of `manim` and add `--GL` right after `render`:
`manim-cue render --GL hello.py Hello`. The `Slide` class is the same for both engines.

## Embed scenes in slides

For a complete example for both engines, see [examples/embed.py](examples/embed.py).
Its three-slide `Embed` deck uses one slider to control two live child scenes,
then moves and scales their views while changing the slider. Each movement has
presenter notes.

```bash
uv run manim-cue render examples/embed.py Embed
uv run manim-cue render --GL examples/embed.py Embed
uv run manim-cue present Embed
```

manim-cue and manim-sceneview work together: a slide is an ordinary Manim scene, so it can hold
a `ChildView` (another scene running live) or a `SceneView` (a video playing as a mobject).
Save this as `talk.py` next to `hello.py`:

```python
from manim import LEFT, PI, RED, RIGHT, Rotate, Scene, Square
from manimcue.slides import Slide, slide_file
from manimsceneview import ChildView, SceneView


class Spinner(Scene):
    """An ordinary scene; ChildView runs it live inside a slide."""

    def construct(self):
        square = Square(color=RED, fill_opacity=1)
        self.add(square)
        self.play(Rotate(square, PI), run_time=2)


class Talk(Slide):
    def construct(self):
        live = ChildView(self, Spinner, height=3).to_edge(LEFT)
        self.add(live)
        self.wait(2)

        self.next_slide(notes="A clip of the first Hello slide, playing inside this slide.")
        clip = SceneView(self, slide_file("slides/Hello.json", 0), height=3, loop=True)
        self.add(clip.to_edge(RIGHT))
        self.play(clip.animate.scale(1.3), run_time=2)
```

```bash
manim-cue render hello.py Hello   # Talk plays a clip of this deck
manim-cue render talk.py Talk
manim-cue present Talk
```

- `ChildView(self, SceneClass, height=...)` runs an ordinary scene inside the slide, one slide
  frame at a time; move and scale it like any other mobject.
- `SceneView(self, video, height=..., loop=...)` plays a video file inside the slide. Use
  `slide_file("slides/Hello.json", 0)` for slide 1 of another rendered deck, or any MP4 path.
- For manimgl, change the `manim` import to `manimlib` and render with `--GL`; the child scene
  must use the same engine as the slide.
- Full API and limitations: [manim-sceneview README](https://github.com/SirJamesClarkMaxwell/manim-sceneview#readme).

## Try the demo deck

The repository has an eleven-slide demo with live panels and video layers. Clone it and run
`powershell -ExecutionPolicy Bypass -File scripts/setup.ps1` on Windows, or
`bash scripts/setup.sh` on Linux/macOS. The scripts install uv if missing, run `uv sync`
and render Orbit followed by Demo. Or, with uv already installed:

```bash
git clone https://github.com/SirJamesClarkMaxwell/manim-cue
cd manim-cue
uv sync
uv run manim-cue render examples/orbit.py Orbit
uv run manim-cue render examples/demo.py Demo
uv run manim-cue present Demo
```

To render with manimgl, add `--GL` immediately after `render`; render Orbit before Demo with
the same engine.

## Presenting

| Key or action | Player behavior |
| --- | --- |
| Right / Left | Next / previous slide |
| Space | Pause/resume base, clips and layer motion; live continues |
| R / V | Replay / reverse previous slide |
| F / H | Fullscreen / hide mouse |
| S | Show presenter state on the presentation screen |
| Q | Quit |
| Click live / Esc | Give keyboard focus to live / return focus to slides |
| MMB / Shift+MMB drag | Orbit / pan the manimgl live camera |
| Alt+LMB / Alt+Shift+LMB / Alt+RMB drag | Touchpad orbit / pan / zoom |
| Wheel / LMB double-click | Zoom / reset to the last cue boundary |

The Info window shows notes, current composition and the next slide. Move it to your second
monitor; fullscreen mode assigns separate screens when two are available. On one monitor,
run `uv run manim-cue present Demo --show-info-window` to show Info explicitly. Before slides 5
and 8, watch the clip in the next-slide preview. On slide 9, the blue square moves behind the
transparent live panel and its letterbox bars. Click the panel to see its custom border.

Camera gestures require an already focused live panel and a press inside its container.
The first click grants focus; dragging plain LMB leaves the camera still. A captured drag
continues outside the panel until release. Losing focus, changing slides or reserving an
entry cancels it. Wheel zoom requires the pointer over the active panel. Cairo ignores views.

ImGui Info uses two columns: the current composition and presenter timer on the left,
the independently playing next slide and scrollable Markdown notes on the right.
Timer pause/restart affects only presenter time; restart preserves its paused state.
A−/A+ changes notes text from 16 to 48 logical pixels (default 28), for the session; math is 1.2× the text size.
Notes support `$inline$` and `$$display$$` math with local MicroTeX and an Agg fallback.

In the ImGui Info window, click a rendered paragraph to edit that block as Markdown.
Blank lines separate blocks; fenced code and `$$` math stay together. Click below the
last block to edit its end. Empty notes offer a clickable placeholder. Changes save
after 500 ms without typing and when changing or leaving blocks, changing slides,
hiding Info or exiting. The editor grows with wrapped lines and the panel scrolls
to the cursor. It uses the
notes font size, word wrap and a monospace font. While the editor or its suggestions
have focus, player keys (including Q, arrows and Space) and gestures are blocked.
Esc closes suggestions first; another Esc renders the block and releases focus.
Clicking elsewhere also ends editing. Read-only and suspended overlays prevent activation.

- Up/Down at the first/last visual row moves to the previous/next block.
- Backspace at the start / Delete at the end joins adjacent blocks, removing their
  blank-line separator. These commands require one cursor, no selection, no modifiers
  and no suggestions popup; holding a key repeats across blocks.
- Undo and selections are limited to the current block activation. Click position
  approximates the source line from the rendered block height. Rendering blocks
  separately loses Markdown context across blank lines (loose lists, reference links).

- Ctrl+B / Ctrl+I wraps the selection in bold / italic, or inserts an empty pair.
- Ctrl+Space offers inline bold, italic, code, links and math, wrapping a selection.
- Typing `$`, `*`, `_`, a backtick, `(`, `[` or `{` wraps selected text and keeps it
  selected. Ctrl+Enter renders and saves the block, including when suggestions are open.
- Ctrl+Backspace / Ctrl+Delete delete the previous / next word, a line break or the
  selection.
- Enter continues lists (`-`, `*`, `+`, `1.`, `1)`), task lists and quotes with the same
  indentation. Numbers advance and checked tasks become unchecked. Enter on an empty
  item removes its marker to end the list. This requires one cursor, no selection,
  no modifiers and no suggestions popup.
- Suggestions show the remaining completion as dim ghost text at the cursor.
  Each newline also produces a line break in rendered notes; inline formulas taller
  than a line get extra room so they do not overlap the line above.
- At the start of a line (after spaces), type `#`, `-`, `*`, `>`, `1`, a backtick or `$` for Markdown
  blocks. In math, a backslash followed by letters offers supported LaTeX commands.
- Use Up/Down to choose, Tab/Enter or a mouse click to insert, Esc to dismiss.
  Suggestions show at most eight prefix matches. Own commands require one cursor;
  Ctrl+Alt (Windows AltGr) does not activate these shortcuts.

Edits are stored in `<folder>/<Scene>.notes.md` beside the deck (`slides` by default),
so rendering the scene again preserves them. Scene code and deck JSON stay unchanged. The UTF-8 file has this format:

```markdown
<!-- manim-cue notes slides=2 -->
<!-- manim-cue slide 1 base=01234567 -->
Edited notes for slide 1.
```

The header records the slide count; each section uses a one-based slide number and
the first eight hex digits of SHA-256 of the rendered notes after LF normalization.
Only overrides are stored. Each section has exactly one extra final newline;
trailing blank lines in notes are preserved. Returning to the rendered text removes
the override. Reading accepts a UTF-8 BOM; writing uses UTF-8 without BOM and LF.
Lines beginning with `<!-- manim-cue` are reserved and refused in edited text.

If the slide count changes or the header is missing, the overlay is suspended and
rendered notes appear. **Zastosuj do obecnych slajdów** explicitly reassigns existing
sections to the current slide numbers. If rendered notes changed after editing,
the overlay still wins and Info reports a conflict. **Z renderu** inserts rendered
notes as an ordinary edit (one Ctrl+Z undoes it). Invalid syntax or UTF-8 makes the
file read-only. Errors appear in the panel; failed saves retain dirty buffers even
when Info is hidden. On exit, unsaved notes go to a unique
`<Scene>.notes.unsaved-<timestamp>-<pid>.md` beside the deck, then the system temp
folder if needed. The path is logged; if both writes fail, full contents go to
stderr and the clipboard.

Limitations: slide numbers are addresses. Reordering without changing the count
can only be detected when rendered notes differ. Concurrent writes by other
processes are unsupported (changes to other sections already present when a save
starts are preserved). No spell checking, word completion or persistent undo history
across slide entries. Web persistence is outside this desktop feature.

Invalid formulas remain visible with an error. The full-height column on the left lazily loads static
thumbnails for the current deck; clicking one jumps directly through the normal entry
barrier. Clicking the current slide does nothing. A jump starts local live history without
an entry cue; a compatible adjacent session may stay alive. Earlier history is discarded.

With ImGui live focus, a physical Right at the end of the **whole sequence**, or Left at
its beginning, returns focus and invokes the usual slide action after the boundary image
is acknowledged. Held-key repeat never advances through this boundary. Pause, loops,
reverse and end-of-deck rules still apply.

## Live Cairo panels

Select the live engine independently of the deck render engine:

```python
LiveLayer(scene_file=Path("examples/live_panel_ce.py"), scene_name="Panel",
          engine="ce-cairo", rect=(0.1, 0.1, 0.4, 0.6),
          session_id="cairo-panel", enter_cue="rotate", background_opacity=0)
```

Import `LiveSceneCE` from `manimcue.live_scene_ce` and implement `build_objects()`;
define `PRESETS`, `SEQUENCE` and `LOOPS` as in `examples/live_panel_ce.py`.
Cues use ordinary CE `self.play()` and `self.wait()`. Keep `construct()` inherited.
Demo slides 10–11 contain two Cairo panels and an Orbit clip, with persistent sessions.
The default live engine is `manimgl`; choosing Cairo does not translate GL objects.
Deck JSON now uses format v4; v2/v3 live layers load as manimgl.

Cairo live supports CE 0.22 2D with a fixed camera and an isotropic 16:9 image inside
the panel. Camera gestures are ignored. Right advances the sequence; Left interpolates
back over 0.6 s. Named entry cues do not add history: Back restores the state before
the last sequence cue, including changes made by intervening named cues. History retains
50 sequence positions. Snapshot support covers standard 2D panel objects, shared children,
add/remove, geometry, styles and updater references; arbitrary Python state and updater
closure state are not restored. Interrupting a cue finishes its animations and logical time,
without simulating the skipped time of independent updaters. Live keeps running while
the base and clips are paused. Empty background and letterbox bars preserve alpha;
arbitrary translucent content follows upstream Cairo blending.

Try the CE panel in the demo:

```bash
uv run --frozen manim-cue present Demo --show-info-window
```

## Author a deck

Use `from manimcue.slides import Slide` for either CE or GL (selected by the render command).
`ThreeDSlide` is also exported. Options passed to `next_slide` describe the slide it opens.

```python
from pathlib import Path
from manimcue.slides import BorderStyle, ClipLayer, Keyframe, LiveLayer, Slide, slide_file

class MyDeck(Slide):
    def construct(self):
        self.next_slide(
            notes="Click live; Esc returns to slides.",
            layers=[
                ClipLayer(file=slide_file("slides/Orbit.json", 0), loop=True,
                          keyframes=[Keyframe(t=0, rect=(0.05, 0.1, 0.4, 0.4))]),
                LiveLayer(scene_file=Path("examples/live_panel.py"), scene_name="Panel",
                          rect=(0.55, 0.1, 0.4, 0.4), session_id="panel", enter_cue="rotate",
                          background_opacity=0, fps=60, thumbnail=None,
                          active_border=BorderStyle(color="cyan", width=10, opacity=0.7),
                          error_border=None),
            ],
        )
        self.wait(2)
```

[`examples/demo.py`](https://github.com/SirJamesClarkMaxwell/manim-cue/blob/main/examples/demo.py) is the complete working deck. `LiveLayer` also supports
`keyframes` and the discriminator `kind="live"`; `ClipLayer` has `rect`, `loop`, `playback_rate`, `thumbnail`, `end_thumbnail`, `keyframes` and `kind="clip"`.
`Keyframe(t=..., rect=...)` interpolates a layer rectangle in active slide time. `slide_file(json, index)`
resolves another rendered deck's base clip (zero-based index).
`SceneView(self, file, height=4, loop=True)` embeds a clip as an animatable Manim mobject;
import it from `manimsceneview`, the [manim-sceneview](https://github.com/SirJamesClarkMaxwell/manim-sceneview)
package installed with manim-cue. See the [complete author API](https://github.com/SirJamesClarkMaxwell/manim-cue/blob/main/docs/api.md) for all fields,
defaults, validation and examples.

## Author a live scene

Subclass `manimcue.live_scene.LiveScene`, implement `build_objects`, and register methods
in `PRESETS` (name → callable taking self). `SEQUENCE` lists names for Right; `LOOPS` is the set
of cues repeated until the next command. See `examples/live_panel.py` and `examples/live_three.py`.
In a standalone live window, Right advances the sequence and Left restores its last snapshot.
A new command interrupts an animation by completing its current animation state.

```bash
uv run manimgl examples/live_panel.py Panel
uv run python -m manimcue.cue rotate
uv run python -m manimcue.cue next back
```

TCP accepts newline-delimited cue names on localhost; `next`/`back` move the sequence cursor,
named cues do not. `MANIMCUE_PORT` sets the standalone port (default 47821); the endpoint is
printed on startup. The client also accepts `--port`. Embedded live workers use private ports.

## How it works

The player composites the base and ordered layers with ImGui/OpenGL in the main and
current Info views. Each live panel runs ManimGL or CE Cairo in a separate process, with one application
thread per process. RGBA frames cross shared memory, while TCP carries cue commands and
status. Adjacent slides with the same compatible `session_id` reuse a live process and its
last frame. Each committed entry saves a checkpoint, including manual sequence history.
Base video, clips and live checkpoint/restore operations prepare behind a readiness barrier;
the group starts after the matching live boundary frame arrives. D17 guarantees shared start and pause
for recorded layers, with accepted drift rather than frame locking; live continues during
player pause. The next-slide preview uses independent muted video loops and static live thumbnails.

For adjacent compatible sessions, **←** restores the live state left on the previous slide,
including manual cues performed there. **V** restores that same boundary state while the base
plays the previous slide in reverse and clips show their last frames. Live does not run backwards.
**R** restores the checkpoint before the current entry and runs its `enter_cue` once, forwards,
even when the base is in reverse. Without `enter_cue`, R only restores the checkpoint.
Forward navigation after going back creates a new branch from the current live state.
Loop repetitions and reverse-to-normal playback do not repeat live entry cues.

Initial opening (including starting in the middle) builds a fresh scene without an entry cue;
a cold forward transition runs the target cue after saving the fresh build. Earlier slides
are never reconstructed. Gaps, different presentations and failed/stopping workers start a
new generation. Layers without `session_id` keep their per-slide lifecycle without checkpoints.

Info and the optional S overlay show checkpoint preparation, the restored beginning or state
left on a slide, and entry cue start/completion. During preparation, including a paused start,
manual live cues and camera gestures are rejected until the worker accepts entry start/release.
Restore finishes while paused; the entry cue waits for playback. A five-second preparation
timeout stops the uncertain worker and lets the base/clips continue. A persistent
`stan live nieprzywrócony` message means the panel is stale; READY alone does not clear it.

## Examples and tests

| File in `examples/` | Purpose |
| --- | --- |
| `orbit.py` | Reusable prerecorded Orbit clip; render first |
| `demo.py` | Eleven-slide tour: loops, live 2D/3D, clip motion, SceneView, GL/CE checkpoints, transparency |
| `live_panel.py` | Interactive 2D presets and 3D camera panel |
| `live_three.py` | Deterministic entry cue for the three-source demonstration |

Run `uv run pytest` (or `uv run --frozen pytest -q -p no:cacheprovider`). GL tests require a
working OpenGL driver; window interaction and two-monitor behavior need a human trial.

## Limits and provenance

Checkpoints cover standard panel mobjects, shared children, geometry, styles, updater callable
references and logical time, together with the sequence cursor/history. Compatible nodes
interpolate for 0.6 s before exact graph restoration; this is not a reversed recording.
Scene attributes, mutable closures, RNG and external resources are not restored or automatically
detected. Repeatable replay requires deterministic cues and the same interruption pattern.
The limit is 50 entry checkpoints and 256 MiB of accounted snapshot/history data, including
working-copy reserve; it is not a process RSS limit. Unsupported data or a missing/evicted
checkpoint leaves the last valid image with a persistent stale-state message and skips the cue.
Partial restore failure stops the worker. There is no history across processes or presentations.
Transparent live
backgrounds and letterbox bars are supported; arbitrary translucent GL objects retain manimgl's
shader blending behavior. Alpha in prerecorded CE/GL clips and reverse encoding is outside
the supported contract. CE live supports fixed-camera Cairo 2D panels; camera gestures and 3D
remain outside that backend's contract.
The next-slide preview freezes layer geometry at `rect_at(0)` and allows independent loop drift.
Layered decks cannot be exported through the upstream file converters.

The fork retains the MIT license, © Jérome Eertmans, in
[src/manimcue/slides/LICENSE.md](https://github.com/SirJamesClarkMaxwell/manim-cue/blob/main/src/manimcue/slides/LICENSE.md). Compared with upstream,
imports use `manimcue.slides`, the CLI is `manim-cue`, IPython magic and the Sphinx directive
are removed, and PyPI version checks are disabled. `.manim-slides.toml` and the upstream logger
name remain compatible. Architectural decisions are in [SPEC.md](https://github.com/SirJamesClarkMaxwell/manim-cue/blob/main/SPEC.md), implementation
contracts in [PLAN.md](https://github.com/SirJamesClarkMaxwell/manim-cue/blob/main/PLAN.md), and reviews in [REVIEW-LOG.md](https://github.com/SirJamesClarkMaxwell/manim-cue/blob/main/REVIEW-LOG.md) (all in Polish).


## ImGui desktop player

ImGui is the desktop player: `uv run --frozen manim-cue present Demo`.
Use `--show-info-window` to show Info on a single monitor.
The Windows and shared PC/Pyodide gates passed (commit ed012bb); desktop
integration is under acceptance, not a performance or full parity claim.

The backend uses GLFW/OpenGL3 and separate main/Info viewports. Media decoding
runs in supervised processes, while application code stays on one thread per
process. Live panels reuse the existing transport and checkpoint history.
Desktop audio is excluded: one warning is emitted per material with an audio
track. Presentations play without sound. The web backend is a later phase.

See `reports/REPORT-10a.md` for test evidence, remaining acceptance checks
and network-dependent tests. Native window appearance,
DPI, focus, two-monitor use, vsync and performance still require acceptance
with an unlocked screen. The existing ImGui experiment remains a separate PoC.


The desktop player warms two single-use live workers per engine used by the current
deck (ManimGL and/or CE Cairo). Idle workers import the backend without loading author
code, allocating frame SHM or creating a scene/GPU context. Active and retiring workers
share a deck-sized process budget with ImGui file decoders; a busy budget delays entry
through the existing five-second preparation deadline. Pools close on player shutdown.

ImGui PC also prepares one normal next slide after the current slide is ready, even
when Info is hidden. Files hold their first frame at t=0; live panels build objects and
hold their first frame without entry cues or checkpoint history. Author `build_objects`
code can therefore run before navigation, including its I/O effects. Only a committed
normal next adopts this work; backward/reverse/replay navigation, jumps, deck/spec
changes and failures discard it. Compatible adjacent live sessions take precedence.
Info preview remains independent. Speculative frame buffers and copies are limited to
128 MiB CPU+GPU; backend/scene RSS and VRAM are measured separately. The web player does not
prefetch. The 0.5-second p95 target remains subject to windowed acceptance.

## Author, credits and license

manim-cue is created and maintained by
[SirJamesClarkMaxwell](https://github.com/SirJamesClarkMaxwell), who conceived the project.
It is released under the [MIT License](https://github.com/SirJamesClarkMaxwell/manim-cue/blob/main/LICENSE).

- **[manim-slides](https://github.com/jeertmans/manim-slides)** by Jérome Eertmans is the
  inspiration for manim-cue and the base of its initial code. The forked part,
  `src/manimcue/slides/`, keeps its original MIT license, © 2022-2024 Jérome Eertmans
  ([LICENSE.md](https://github.com/SirJamesClarkMaxwell/manim-cue/blob/main/src/manimcue/slides/LICENSE.md)).
- **[Manim Community](https://github.com/ManimCommunity/manim)** and
  **[manimgl](https://github.com/3b1b/manim)** by Grant Sanderson (3Blue1Brown) are the
  animation engines that render slides and live panels.
- **[imgui-bundle](https://github.com/pthom/imgui_bundle)** by Pascal Thomet powers the
  desktop player.
