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

## Zostaje — wydanie z GitHuba (decyzja prelegenta 2026-11-08, PLAN 11d/9)

Kroki 6–7 (TestPyPI, PyPI) wstrzymane; wracają tylko na decyzję prelegenta, z jego tokenem,
i wtedy zależność `manim-sceneview` znów wersyjna. Kryterium 1 opisuje stan z 2026-11-06
(`pip install manim-cue`); README instaluje teraz z GitHuba (`uv tool install git+…`).
Zamiast 6–7 — punkt 9, po zgodzie prelegenta: push `manim-sceneview` `main` i tag `v0.1.0`
→ zależność `manim-sceneview[ce,gl] @ git+…@v0.1.0` w manim-cue, `uv lock` → smoke
`uv tool install` z lokalnego `git+file://` → merge `develop` do `main`, push, tag `v0.1.0`
→ smoke z GitHuba `@v0.1.0`. Wynik dopisany poniżej po wykonaniu.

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

## Punkt 8 — przykłady, krycie ChildView, GL wait (codex)

Wykonano 2026-11-10 według PLAN 11d/8, 8.0 i 8.1 po rundzie 35.
Bez commitów, tagów, push ani zmian `pyproject.toml`/`uv.lock` w obu repo.
Punkt 9 nie był wykonywany. Nie zmieniano Manima ani głównego katalogu
`D:\Programming\Python\manim\manim-cue` i jego środowiska.

### Zmienione pliki

- **manim-sceneview:** `src/manimsceneview/_child_ce.py`, `_child_gl.py`,
  `tests/test_child_view.py`, nowe `examples/slider_ce.py`, `examples/slider_gl.py`,
  nowe `tests/test_examples.py`, `README.md` (Examples).
- **manim-cue, worktree feat/11d-examples:** nowe `examples/embed.py`,
  `src/manimcue/slides/slide/manimlib.py`, `tests/slides/test_slide.py`,
  `README.md` (Embed scenes in slides), niniejszy raport.

CE przechowuje `view_opacity` poza pikselami dziecka i nakłada je na kanał alfa
przechwyconej klatki; interpolacja nie miesza treści kopii. GL interpoluje własne
`view_opacity` w `Mobject.interpolate` i przekazuje je do `FrameTexture.data['opacity']`
podczas rysowania. Nie zmienia fill/stroke prostokąta; test sprawdza ich zerowe krycie.
Dziecko krokuje podczas FadeIn i FadeOut (co najmniej 18 kroków na sekundę przy 20 fps).

Oba samodzielne pliki przykładów zawierają `Sliders`, dzieci `Wave`/`Spinner`,
samodzielne `Source` i `Scrub`. Suwak to `self.k`, NumberLine, znacznik i DecimalNumber
z updaterami. Dzieci czytają k z gospodarza, a ich długie wait kończy zamknięcie widoku.
`Group.arrange`, FadeIn i równoczesne scale/shift pokazują użycie widoków jako mobjectów.
`Source` trwa 4 s; `Scrub` mapuje [0,1] na [0,4] s i cofa do 1 s, następnie idzie do 3 s.
Komendy i wyjścia CE/GL podano w docstringach i README.
Deck `Embed(Slide)` ma przełącznik MANIM, lokalnie zdefiniowane dzieci, trzy slajdy
z notatkami i ruchami suwaka. Nie używa FadeIn/FadeOut/set_opacity na widokach.

### Potwierdzenie 8.0 przed i po poprawce

Test dekoduje rzeczywisty MP4 (PyAV), próbkuje biały środek dziecka na czarnym tle.
Kolejność próbek: początek/połowa/koniec FadeIn, połowa/koniec FadeOut,
koniec `.animate.set_opacity(0.5)`.

| Silnik | Przed poprawką | Po poprawce |
|---|---|---|
| CE | 1 / 1 / 1 / 1 / 0 / 1 | 0 / 0,4941 / 1 / 0,4941 / 0 / 0,4941 |
| GL | 1 / 1 / 1 / 1 / 0 / 1 | 0,0471 / 0,5451 / 1 / 0,4510 / 0 / 0,4941 |

GL zapisuje pierwszą próbkę po 1/fps, stąd około 0,05 zamiast dokładnego zera.
Tolerancja testu: 0,09, uwzględnia próbkowanie i kompresję.
Czerwony przebieg wykonano **przed zmianą adapterów**, po uzupełnieniu greenlet:
`.venv/Scripts/python.exe -m pytest tests/test_child_view.py -k child_opacity -q --basetemp=.tmp/opacity-red3 -o cache_dir=.tmp/pytest-cache`
→ **0 passed, 2 failed, 0 skipped, 36 deselected**, błędy asercji pikseli w CE i GL.
Pierwszy zielony przebieg z `--basetemp=.tmp/opacity-green` → **2 passed, 0 failed,
0 skipped, 36 deselected**. Końcowe mocniejsze asercje krokowania i niewidocznego
prostokąta GL przeszły także w pełnym zestawie.

### Kryteria obrazu 8(b)–(d)

Są automatycznymi testami, nie tylko jednorazowym oglądaniem. MAE poniżej jest
średnią bezwzględną różnicą kanałów RGB w skali 0–255.

- **(b), nieruchome widoki**, k=0 (t=0,75 s) i k=0,75 (t=2,3 s): osobne regiony
  Wave / Spinner mają MAE **CE 1,1338 / 1,9406; GL 1,2647 / 2,0570**. Każdy region
  musi przekroczyć 1; geometria widoków zmienia się dopiero po tych próbkach.
- **(c), cofnięty Scrub**, t gospodarza=4,4 s, k=0,25, oczekiwane Source=1 s ±1 klatka:
  MAE całego widoku **CE 0,0772; GL 0,0623**. Dodatkowo sprawdzana jest obecność kropki,
  MAE na sumie masek jej czerwonych pikseli (**CE 8,7320; GL 7,4488**, próg 15)
  i odległość środków kropki (**CE 0,2311 px; GL 0,1417 px**, próg 2 px).
  Kontrola pierwszego planu zapobiega zaliczeniu przez samą zgodność czarnego tła.
- **(d), Embed:** **3 slajdy** w obu silnikach, dokładne notatki zgodne z trzema ruchami.
  Liczby klatek: **CE [28,20,20] przy 15 fps; GL [54,39,39] przy 30 fps**.
  Różnice początku i końca każdego slajdu w regionie dzieci:
  **CE [0,8067; 0,3974; 2,0146], GL [0,8995; 0,6484; 2,0414]** (próg >0,1).
  Różnice ostatniej i pierwszej klatki po obu stronach next_slide:
  **CE [0,1046; 0,0932], GL [0,3668; 0,4394]** (próg <1).
  Zatem treść zmienia się na każdym slajdzie, a granice zachowują ciągłość obrazu.

### Ustalenia i implementacja 8.1

Zbadano **manimgl 1.7.2**, pliki poniżej względem
`manim-cue-11d-ex/.venv/Lib/site-packages/manimlib/`:

- `scene/scene.py:461–473`: zwykła progresja to `arange(0,duration,1/fps)+1/fps`;
  skip daje pojedynczy krok czasu, a warunek stop wymusza progresję również przy skip.
- `scene/scene.py:513–533`: pre_play aktualizuje skipping i otwiera writer tylko bez skip;
  post_play zamyka writer tylko bez skip, ale **zawsze** zwiększa natywne num_plays.
- `scene/scene.py:590–620`, `:622`: wait aktualizuje dziecko także dla dt=0, następnie
  emituje klatkę **przed** sprawdzeniem stop_condition; wait_until deleguje do wait.
- `scene/scene.py:257`: emit_frame nie zapisuje przy skip_animations.
- `scene/scene.py:444–451`: start_at_animation_number odblokowuje zapis w pre_play
  na podstawie natywnego num_plays; end_at może zakończyć scenę.
- `scene/scene_file_writer.py:182–188`: segment powstaje przez begin/end_animation
  przy subdivide_output i write_to_movie; `:284–304` zapisuje bajty i zamyka FFmpeg.
- `src/manimcue/slides/slide/base.py:357–360`: fork liczył każde play po powrocie;
  `:626–633` odejmował start_at od granic slajdów. Samo pomijanie pustych/skipped wait
  przy zachowaniu tego licznika play i offsetu rozjechałoby granice.

Jednorazowa próba **natywnego**, niepoprawianego Scene przy 10 fps
(`.venv/Scripts/python.exe .tmp/native_probe.py`, zapis `.tmp/native-probe.txt`):

| Przypadek | num_plays | Czas sceny | Zapis |
|---|---:|---:|---|
| wait(0) | 1 | 0 | 00000.mp4 bez strumienia wideo (PyAV: IndexError) |
| wait_until(True), max_time=0,4 | 1 | 0,1 | 1 klatka |
| skip_animations=True, wait(0,4) | 1 | 0,4 | brak pliku |
| start_at=1, dwa wait(0,4) | 2 | 0,8 | tylko 00001.mp4, 4 klatki |

Poprawka pozostaje w forku: GL play i wait liczą wyłącznie niepominięte, niepuste
segmenty (w testach samego construct: takie same animacje kwalifikujące się do zapisu).
GL nie odejmuje ponownie start_at od granic; CE i BaseSlide pozostają bez zmian.
wait(0) i wait ujemne nie otwierają pustego writera; zachowują update_skipping_status,
update_mobjects(0) i natywne num_plays, więc następne indeksy oraz start_at nadal pasują.
Istniejący test licznika uzupełniono o wait(0).

Nowy test renderu (9 wariantów) sprawdza `play; wait; next_slide; play` przy 10 fps:
normalnie **[8,4]** klatek dla wait(0,4), **[4,4]** dla wait(0), **[5,4]** dla
wait_until(True). Przy start_at=1 odpowiednio **[4,4] / [4] / [1,4]**, przy start_at=2
zawsze **[4]**. Osobny test potwierdza zerowy licznik przy skipped play/wait/wait_until.

### Wyniki testów i środowisko

Sandbox nie udostępnia domyślnego cache uv do zapisu; z UV_CACHE_DIR w repo
`uv sync --offline` nie znalazł pakietów, a `uv sync`/sceneview `uv sync --all-extras`
nie mogły pobrać zależności (sieć zablokowana; w cue także błąd dostępu do FETCH_HEAD).
Nie zmieniano locków. Do sceneview uzupełniono brakujący greenlet 3.5.6 cp313 z lokalnego,
odczytywanego cache uv. Osobne `.venv` worktree cue odtworzono z pakietów lokalnego cache
zgodnych z lockiem; manimgl 1.7.2 i audioop uzupełniono lokalnie. Bez modyfikacji silników.
W `.tmp/pinned-sceneview` cue znajduje się kopia źródeł z **git show d7f5c2a**, bez nowej
poprawki krycia. Import manimsceneview w cue wskazuje właśnie tę kopię, nie lokalny kod
sceneview po poprawce. Pliki pomocnicze i środowiska są ignorowane przez git.

Zmienne dla poniższych komend: `UV_CACHE_DIR=$PWD/.cache/uv`, `TEMP=$PWD/.tmp`,
`TMP=$PWD/.tmp`. Opcja `--no-sync` omija niemożliwą synchronizację sieciową;
`python -m pytest` zapewnia użycie interpretera danego repo.

| Repo i komenda | Passed | Failed | Skipped | Inne |
|---|---:|---:|---:|---|
| sceneview: `uv run --no-sync python -m pytest -q --basetemp=.tmp/full2 -o cache_dir=.tmp/pytest-cache` | 54 | 0 | 0 | 113,53 s; GPU włączone |
| sceneview, końcowe mocniejsze (c): `uv run --no-sync python -m pytest tests/test_examples.py -q -s --basetemp=.tmp/examples3 -o cache_dir=.tmp/pytest-cache` | 2 | 0 | 0 | 23,53 s; oba silniki, wszystkie 6 renderów |
| cue: `uv run --no-sync python -m pytest tests/slides/test_slide.py -m slow -q --basetemp=.tmp/slides-full3 -o cache_dir=.tmp/pytest-cache` | 62 | 0 | 0 | 136,95 s; CE, CE OpenGL, GL |
| cue, końcowa asercja wait(0): `uv run --no-sync python -m pytest tests/slides/test_slide.py -m slow -k gl_wait_counts_as_animation -q --basetemp=.tmp/wait-count-final -o cache_dir=.tmp/pytest-cache` | 1 | 0 | 0 | 61 deselected |

Po pełnych przebiegach zmieniono wyłącznie końcowe asercje wspomniane w tabeli oraz
kolor kropki Source (`set_color`, bo GL Dot domyślnie ustawia białe fill_color mimo color).
Zmiany sprawdzono odpowiednimi testami z tabeli. Wcześniejszy pełny cue miał
61 passed / 1 failed: zbyt wysoki próg MAE (>0,5) w nowym teście Embed; skorygowano
na >0,1 i ponowiono cały plik do 62 passed. Pierwszy smoke przykładów CE wymagał
LaTeX przez DecimalNumber; zastąpiono jego cyfry standardowym Text (`mob_class=Text`),
bez nowej zależności. Przykłady GL używają natywnego DecimalNumber.

`ruff check` wszystkich zmienionych plików Pythona sceneview przechodzi; w cue przechodzi
z `--ignore UP047,B023` (dwa istniejące ostrzeżenia poza zmianą: init_slide i test cache).
`git diff --check` przechodzi w obu repo.

### Odstępstwa i czego nie sprawdzono

Nie ma odstępstw funkcjonalnych od 8/8.0/8.1. Zakres GL play oraz odjęcia offsetu
musiał zostać dostosowany razem z wait, żeby zachować zgodność z rzeczywistymi segmentami
przy skip/start_at; nie wystarczał warunek w samym wait. Jedyna zmiana sposobu uruchomienia
testów to lokalne odtworzenie środowiska i `uv run --no-sync` z powodu sandboxa/sieci.
Nie wykonywano pełnego `pytest -m ""` cue (zgodnie z podziałem robi Claude), próby
prezentera w oknie, instalacji z GitHuba, pakowania ani wydania z punktu 9.
Dotychczasowe ograniczenia platformy, stałej kamery ChildView i dekodowania wstecz
pozostają opisane w README. Poprawka krycia sceneview nie jest jeszcze opublikowana;
Embed celowo działa na d7f5c2a bez animacji krycia widoków.
