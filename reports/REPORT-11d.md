# Raport 11d — pakowanie i wydanie (D51)

Wykonawca: Claude (2026-11-06), bez codex — zmiany konfiguracyjne i próby z siecią.

## Kryteria 1–5

1. **Metadane.** Oba pakiety: `license = "MIT"`, `license-files`, `authors`
   SirJamesClarkMaxwell, `project.urls`, klasyfikatory Alpha i Windows. W `METADATA` obu wheeli
   `License-Expression: MIT`; manim-cue ma `License-File: LICENSE` i
   `src/manimcue/slides/LICENSE.md`. README manim-cue: sekcja „Install” (`pip install manim-cue`)
   z wymaganiami (OpenGL 3.3, ffmpeg dla `--GL`, LaTeX dla `Tex`/`MathTex`, Cairo/Pango na
   Linuksie) i zdaniem „Tested with CPython 3.13 on Windows 11”; względne linki README zamienione
   na adresy GitHuba (PyPI ich nie rozwiązuje). manim-sceneview: wymagania i testowane wersje,
   wzmianka o ChildView we wstępie.
   **Odstępstwo od PLAN:** manim-sceneview ma `requires-python = ">=3.11"` (nie `>=3.13`),
   bo Manim CE 0.22 wspiera 3.11 i pakiet przechodzi testy na 3.11: wheel `[ce,gl]` w świeżym
   venv CPython 3.11.12 — **48 passed**, 2 niepowodzenia to `test_12_readme` (testy skopiowane
   poza repo, brak `README.md` obok — środowiskowe). Klasyfikatory 3.11 i 3.13. manim-cue `>=3.13`.
2. **Zależności w METADATA.** manim-sceneview: `greenlet>=3.0`, `[ce]` `manim<0.23,>=0.22`,
   `[gl]` `manimgl<1.8,>=1.7.2`. manim-cue: `manim-sceneview[ce,gl]<0.2,>=0.1`,
   `imgui-bundle==1.93.0`, `pyopengl==3.1.10`; bez ścieżki lokalnej.
3. **sdist z jawną listą** `[tool.hatch.build.targets.sdist] include` z kotwicą `/` (bez niej
   hatchling dopasowywał `README.md`/`LICENSE` na każdej głębokości i wciągał
   `experiments/*/README.md` oraz `.tmp/.../LICENSE`). Bez `reports/`, `experiments/`, `videos/`,
   `media/`, `slides/`, `.tmp/`, testów. `uv build` buduje wheel z rozpakowanego sdist w katalogu
   tymczasowym poza repo; `tool.uv.sources` nie wpływa na build (tylko na `uv sync`/`lock`).
   Zasoby własne w wheelu: `manimcue/slides/templates/{revealjs,firebase_sync}.html`,
   `README.md`, `py.typed`, `LICENSE.md`; zasoby zależności (fonty LaTeX MicroTeX, font
   HelloImGui) przychodzą z `imgui_bundle` — sprawdzone w świeżym venv.
4. **`uv build` + `uvx twine check`**: 4× PASSED, bez ostrzeżeń.
5. **Instalacja z wheeli w świeżych venv poza repo** (CPython 3.13, `uv venv` + `uv pip install`):
   - (a) `manim-sceneview[ce]`: scena CE z `ChildView` i `SceneView` (klip wyrenderowany
     w tym samym venv) — render OK, klatki poprawne.
   - (b) `manim-sceneview[gl]`: to samo w manimgl — render OK, obraz zgodny z CE.
   - (c) `manim-cue` (wheel + `--find-links` na dist manim-sceneview): brak PySide6/Qt
     w środowisku; `manim-cue --help`; `render` Orbit i Demo w CE oraz `render --GL` w GL — OK;
     `convert Orbit orbit.html` w obu — OK (Demo ma warstwy, eksport warstw odrzucany zgodnie
     z README); `present Demo --skip-all --exit-after-last-slide` w oknie ImGui dla decku CE
     (z `Demo.notes.md`: polskie znaki i wzór `\int\limits_a^b`) i GL — exit 0;
     `imgui_microtex.init` z fontami z zainstalowanego `imgui_bundle` — OK.
     Wizualna kontrola notatek w Info — próba prelegenta.

## Artefakty

| Plik | sha256 |
|---|---|
| `manim-cue/dist/manim_cue-0.1.0-py3-none-any.whl` | `f0e92360c608bc8e15c7331fb1092a82df0445d89425ed6560155c54db4c80d9` |
| `manim-cue/dist/manim_cue-0.1.0.tar.gz` | `8578b82f20dd9b5cc1e1c859946a75278a7d9548b207e31b45f14a1d4446cb68` |
| `manim-sceneview/dist/manim_sceneview-0.1.0-py3-none-any.whl` | `8fff8866662bf5df8114a32e19b4ce121737ea081afec8a3b5ff07c683c395ad` |
| `manim-sceneview/dist/manim_sceneview-0.1.0.tar.gz` | `fb9f1b0001f403bcc71ccf7e176098933e64cae7004545d9053838880bbc78f8` |

## Zostaje

6. TestPyPI — wysyła prelegent swoim tokenem (poza repo i rozmową), potem Claude: instalacja
   naszych dwóch wheeli pobranych z TestPyPI (`--no-deps`), zależności z PyPI, smoke 5a–c.
7. PyPI — tylko po jawnej zgodzie prelegenta. Kolejność: manim-sceneview na PyPI → w manim-cue
   usunięcie `[tool.uv.sources]` i notki o klonie z README, `uv lock`, przebudowa → manim-cue
   na PyPI → merge `develop` do `main`, push, tag `v0.1.0` w obu repo.

## Listy plików

### manim-sceneview sdist
```
manim_sceneview-0.1.0/src/manimsceneview/__init__.py
manim_sceneview-0.1.0/src/manimsceneview/_child_ce.py
manim_sceneview-0.1.0/src/manimsceneview/_child_gl.py
manim_sceneview-0.1.0/src/manimsceneview/child_view.py
manim_sceneview-0.1.0/src/manimsceneview/engine.py
manim_sceneview-0.1.0/src/manimsceneview/frame_source.py
manim_sceneview-0.1.0/src/manimsceneview/media.py
manim_sceneview-0.1.0/src/manimsceneview/scene_view.py
manim_sceneview-0.1.0/.gitignore
manim_sceneview-0.1.0/LICENSE
manim_sceneview-0.1.0/README.md
manim_sceneview-0.1.0/pyproject.toml
manim_sceneview-0.1.0/PKG-INFO
```
### manim-sceneview wheel
```
manimsceneview/__init__.py
manimsceneview/_child_ce.py
manimsceneview/_child_gl.py
manimsceneview/child_view.py
manimsceneview/engine.py
manimsceneview/frame_source.py
manimsceneview/media.py
manimsceneview/scene_view.py
manim_sceneview-0.1.0.dist-info/METADATA
manim_sceneview-0.1.0.dist-info/WHEEL
manim_sceneview-0.1.0.dist-info/licenses/LICENSE
manim_sceneview-0.1.0.dist-info/RECORD
```
### manim-cue sdist
```
manim_cue-0.1.0/src/manimcue/__init__.py
manim_cue-0.1.0/src/manimcue/cue.py
manim_cue-0.1.0/src/manimcue/frame_buffer.py
manim_cue-0.1.0/src/manimcue/live_checkpoint.py
manim_cue-0.1.0/src/manimcue/live_entry.py
manim_cue-0.1.0/src/manimcue/live_pool.py
manim_cue-0.1.0/src/manimcue/live_scene.py
manim_cue-0.1.0/src/manimcue/live_scene_ce.py
manim_cue-0.1.0/src/manimcue/live_session.py
manim_cue-0.1.0/src/manimcue/live_transport.py
manim_cue-0.1.0/src/manimcue/live_worker.py
manim_cue-0.1.0/src/manimcue/media.py
manim_cue-0.1.0/src/manimcue/player/__init__.py
manim_cue-0.1.0/src/manimcue/player/app.py
manim_cue-0.1.0/src/manimcue/player/clock.py
manim_cue-0.1.0/src/manimcue/player/controller.py
manim_cue-0.1.0/src/manimcue/player/decoder_worker.py
manim_cue-0.1.0/src/manimcue/player/desktop.py
manim_cue-0.1.0/src/manimcue/player/geometry.py
manim_cue-0.1.0/src/manimcue/player/info.py
manim_cue-0.1.0/src/manimcue/player/input.py
manim_cue-0.1.0/src/manimcue/player/keys.py
manim_cue-0.1.0/src/manimcue/player/live.py
manim_cue-0.1.0/src/manimcue/player/manifest.py
manim_cue-0.1.0/src/manimcue/player/notes_complete.py
manim_cue-0.1.0/src/manimcue/player/notes_math.py
manim_cue-0.1.0/src/manimcue/player/notes_overlay.py
manim_cue-0.1.0/src/manimcue/player/prefetch.py
manim_cue-0.1.0/src/manimcue/player/sources_av.py
manim_cue-0.1.0/src/manimcue/player/stage.py
manim_cue-0.1.0/src/manimcue/player/state.py
manim_cue-0.1.0/src/manimcue/player/textures.py
manim_cue-0.1.0/src/manimcue/slides/__init__.py
manim_cue-0.1.0/src/manimcue/slides/__main__.py
manim_cue-0.1.0/src/manimcue/slides/__version__.py
manim_cue-0.1.0/src/manimcue/slides/checkhealth.py
manim_cue-0.1.0/src/manimcue/slides/commons.py
manim_cue-0.1.0/src/manimcue/slides/config.py
manim_cue-0.1.0/src/manimcue/slides/convert.py
manim_cue-0.1.0/src/manimcue/slides/defaults.py
manim_cue-0.1.0/src/manimcue/slides/logger.py
manim_cue-0.1.0/src/manimcue/slides/py.typed
manim_cue-0.1.0/src/manimcue/slides/render.py
manim_cue-0.1.0/src/manimcue/slides/utils.py
manim_cue-0.1.0/src/manimcue/slides/present/__init__.py
manim_cue-0.1.0/src/manimcue/slides/slide/__init__.py
manim_cue-0.1.0/src/manimcue/slides/slide/animation.py
manim_cue-0.1.0/src/manimcue/slides/slide/base.py
manim_cue-0.1.0/src/manimcue/slides/slide/manim.py
manim_cue-0.1.0/src/manimcue/slides/slide/manimlib.py
manim_cue-0.1.0/src/manimcue/slides/templates/README.md
manim_cue-0.1.0/src/manimcue/slides/templates/__init__.py
manim_cue-0.1.0/src/manimcue/slides/templates/firebase_sync.html
manim_cue-0.1.0/src/manimcue/slides/templates/revealjs.html
manim_cue-0.1.0/src/manimcue/slides/wizard/__init__.py
manim_cue-0.1.0/.gitignore
manim_cue-0.1.0/LICENSE
manim_cue-0.1.0/README.md
manim_cue-0.1.0/pyproject.toml
manim_cue-0.1.0/src/manimcue/slides/LICENSE.md
manim_cue-0.1.0/PKG-INFO
```
### manim-cue wheel
```
manimcue/__init__.py
manimcue/cue.py
manimcue/frame_buffer.py
manimcue/live_checkpoint.py
manimcue/live_entry.py
manimcue/live_pool.py
manimcue/live_scene.py
manimcue/live_scene_ce.py
manimcue/live_session.py
manimcue/live_transport.py
manimcue/live_worker.py
manimcue/media.py
manimcue/player/__init__.py
manimcue/player/app.py
manimcue/player/clock.py
manimcue/player/controller.py
manimcue/player/decoder_worker.py
manimcue/player/desktop.py
manimcue/player/geometry.py
manimcue/player/info.py
manimcue/player/input.py
manimcue/player/keys.py
manimcue/player/live.py
manimcue/player/manifest.py
manimcue/player/notes_complete.py
manimcue/player/notes_math.py
manimcue/player/notes_overlay.py
manimcue/player/prefetch.py
manimcue/player/sources_av.py
manimcue/player/stage.py
manimcue/player/state.py
manimcue/player/textures.py
manimcue/slides/LICENSE.md
manimcue/slides/__init__.py
manimcue/slides/__main__.py
manimcue/slides/__version__.py
manimcue/slides/checkhealth.py
manimcue/slides/commons.py
manimcue/slides/config.py
manimcue/slides/convert.py
manimcue/slides/defaults.py
manimcue/slides/logger.py
manimcue/slides/py.typed
manimcue/slides/render.py
manimcue/slides/utils.py
manimcue/slides/present/__init__.py
manimcue/slides/slide/__init__.py
manimcue/slides/slide/animation.py
manimcue/slides/slide/base.py
manimcue/slides/slide/manim.py
manimcue/slides/slide/manimlib.py
manimcue/slides/templates/README.md
manimcue/slides/templates/__init__.py
manimcue/slides/templates/firebase_sync.html
manimcue/slides/templates/revealjs.html
manimcue/slides/wizard/__init__.py
manim_cue-0.1.0.dist-info/METADATA
manim_cue-0.1.0.dist-info/WHEEL
manim_cue-0.1.0.dist-info/entry_points.txt
manim_cue-0.1.0.dist-info/licenses/LICENSE
manim_cue-0.1.0.dist-info/licenses/src/manimcue/slides/LICENSE.md
manim_cue-0.1.0.dist-info/RECORD
```
