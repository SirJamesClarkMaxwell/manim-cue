# Raport 11b — wydzielenie `manim-sceneview` (D51)

Data: 2026-11-06. Wykonał Claude (codex zablokowany limitem użycia do 5:51).
Repo pakietu: `../manim-sceneview` (github.com/SirJamesClarkMaxwell/manim-sceneview),
commit `83081c7`; strona `manim-cue`: gałąź `f11b-sceneview`.

## Pakiet

- `src/manimsceneview/{__init__,scene_view,frame_source,engine,media}.py` — kopia
  `src/manimcue/{scene_view,frame_source}.py` i `video_info` z `media.py` z `manim-cue` `b96f7ae`.
- `SceneView` to leniwa fabryka: `engine.engine_of` porównuje MRO klasy sceny z klasą `Scene`
  modułów `manim.scene.scene` / `manimlib.scene.scene` już obecnych w `sys.modules`; klasa
  widoku danego silnika powstaje przy pierwszym wywołaniu (`functools.cache`). Brak obu
  silników → `ImportError` z nazwami extra `[ce]` i `[gl]`; obca klasa → `TypeError`.
- `FrameSource` importuje `video_info` z `manimsceneview.media` — bez modeli slajdów.
- Odsyłacze do rund recenzji `manim-cue` usunięte z komentarzy (w osobnym repo nie prowadzą
  nigdzie); treść uzasadnień zostaje.
- Metadane: MIT (PEP 639, `License-Expression: MIT`), autor SirJamesClarkMaxwell,
  `requires-python >=3.11` (jak Manim CE 0.22), baza `av`, `numpy`, `pillow`; `[ce]`
  `manim>=0.22,<0.23`, `pillow<13`; `[gl]` `manimgl>=1.7.2,<1.8`, `audioop-lts` (3.13+),
  `setuptools<80.10.2`. README (EN) z sekcją „Author, credits and license”: autor, manim-cue
  i manim-slides (Jérome Eertmans) jako pochodzenie, Manim CE, manimgl, PyAV.
- `greenlet` dojdzie w 11c razem z `ChildView`.

## Kryteria

1. **Harness na natywnych rendererach — zaliczone.** `tests/test_scene_view.py` renderuje
   zwykłe `Scene` (`tests/scenes/scene_view_{ce,gl}.py`) przez `python -m manim render -ql`
   i `python -m manimlib -w -l --video_dir`; bez `manimcue.slides` i `Slide`. Oś czasu jak w F6a,
   druga część (wznowienie) w tym samym pliku od 3,5 s. manimgl dostaje `custom_config.yml`
   w katalogu roboczym (czarne tło, cache w `tmp_path`). Silniki importowane tylko
   w podprocesach (manimgl parsuje `sys.argv` przy imporcie).
2. **Izolacja importów — zaliczone** (testy w podprocesie): `import manimsceneview` nie ładuje
   `manimcue`, `imgui_bundle`, `manim`, `manimlib`; widok CE nie ładuje `manimlib`, widok GL nie
   ładuje `manim`; przy obu silnikach zaimportowanych każdy widok jest `ImageMobject` właściwego
   silnika i nie drugiego.
3. **Osobne venv z wheela — zaliczone.** `uv build` (wheel + sdist), venv w scratchpadzie poza
   oboma repo, instalacja z wheela, `python -I`, bez `PYTHONPATH`, testy skopiowane obok:

   | venv | Python | wynik |
   | --- | --- | --- |
   | baza | 3.13.2 | import z site-packages; `SceneView(object(), …)` → ImportError z `[ce]` i `[gl]` |
   | baza | 3.11.12 | jak wyżej |
   | `[ce]` | 3.13.2 | 9 passed (FrameSource, Playback, izolacja CE, oś czasu, dwa widoki, cache) + TypeError |
   | `[ce]` | 3.11.12 | 9 passed + TypeError |
   | `[gl]` | 3.13.2 | 9 passed (w tym render osi czasu i dwóch widoków manimgl) |

   `METADATA` wheela `manim-cue`: `Requires-Dist: manim-sceneview[ce,gl]<0.2,>=0.1`, bez ścieżki
   lokalnej (`tool.uv.sources` nie trafia do metadanych); w wheelu brak `scene_view`/`frame_source`.
4. **`manim-cue` — Demo:** render CE `examples/demo.py Demo` z nowym importem i render tym
   samym wejściem (Orbit z `slides/` głównego repo) starym kodem (`manimcue.scene_view`):
   slajd 6 — 300 klatek 1920×1080, maksymalna różnica pikseli **0**. Render w `slides/`
   głównego repo z 2026-11-05 różni się od obu w obszarze widoku od 1 s — powstał z innym
   materiałem wejściowym; stary kod renderuje dziś identycznie jak nowy, więc to nie zmiana
   obrazu przez 11b. Pełne `pytest -m ""`: wynik niżej.

## Zmiany w `manim-cue`

- Usunięte `src/manimcue/{scene_view,frame_source}.py`, `tests/test_scene_view.py`,
  `tests/scenes/scene_view_{ce,gl}.py` (przeniesione do pakietu).
- `manimcue.media` importuje `video_info` z `manimsceneview.media`.
- `pyproject.toml`: `manim-sceneview[ce,gl]>=0.1,<0.2`; `[tool.uv.sources]` ścieżka
  `../manim-sceneview` (editable) — do usunięcia przed wydaniem (11d).
- `examples/demo.py`, README, `docs/api.md`: import `from manimsceneview import SceneView`;
  README: klon `../manim-sceneview` warunkiem `uv sync` do czasu wydania.

## Pełny przebieg

`pytest -m "" -q -ra` w venv worktree: **911 passed, 6 skipped** w 704,60 s (919 w 11a minus
8 testów SceneView przeniesionych do pakietu). Pominięcia środowiskowe jak w 11a: 4× pomiar D48,
Pyodide bez Playwright, korpus TeX manimgl. Kryterium 4 zaliczone. Po przebiegu `uv lock`
ponownie — pakiet dostał zależność `greenlet` pod 11c. Czas 11b: ~1,5 h z budżetu 7 h.
