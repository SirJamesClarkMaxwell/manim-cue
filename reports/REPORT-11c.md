# Raport 11c-G — adapter ChildView dla ManimGL 1.7.2

Data: 2026-11-06. Worktree `manim-cue-11cg`, gałąź `f11c-gl-gate`.
Zakres: wyłącznie eksperyment `experiments/f11c_gl_child/` i ten raport.
Bez commitów, zmian Manima, zależności projektu ani `.venv`.

## Werdykt i stan bramki

**Wykonalne bez łatania Manima na poziomie rysowania i architektury adaptera;
pełna bramka pozostaje NIEZALICZONA do uruchomienia greenleta.** Nie ma podstaw
do ogłoszenia PASS dla krokowania ani do uznania adaptera za gotowy do pakietu.
To blokada środowiska, nie wykazana niewykonalność GL. Zalecana droga: wspólny
kontekst GPU, oddzielne FBO dziecka i bezpośrednie próbkowanie jego tekstury.

Rzeczywiście wykonano test obu dróg D52 oraz wariantu GPU→CPU→GPU na
NVIDIA GeForce RTX 4060/PCIe/SSE2. `draw_check.py` sprawdził czerwony obiekt,
widoczność tła gospodarza pod pustą częścią ramki oraz obiekt po przesunięciu
i skali ramki. Wszystkie trzy warianty: PASS. To **nie** jest dowód zgodności
pikseli z zegarem dziecka: test rysowania celowo nie używa greenleta.

`gate.py` jest przygotowany do renderu MP4 gospodarza bez okna i zwraca JSON
z PASS/FAIL na kryterium. Tutaj wykonanie kończy się na braku `greenlet`;
`.tmp/f11c-gl-child/result.json` zawiera FAIL / `not executed` oraz traceback.
Nie zastępowano greenleta atrapą ani wątkiem.

## Pomiar wykonany

1280×720, 150 klatek (odpowiednik 5 s przy 30 fps), 20 mobjectów: kwadrat
i 19 kół. Nieruchoma treść; ramka przesunięta i przeskalowana przed pomiarem.
Bez kodowania filmu, krokowania i animacji. `ctx.finish()` w każdej próbce
uwzględnia ukończenie pracy GPU. Koszt widoku obejmuje rysowanie dziecka,
transfer, kompozycję i synchronizację; wektorowo także kopiowanie i alokacje.

| Droga | Czas gospodarza, 150 klatek | Koszt widoku średnio | p95 |
| --- | ---: | ---: | ---: |
| GPU, wspólna tekstura | 0,107 s | 0,653 ms | 0,813 ms |
| GPU→CPU→GPU, RGBA8 | 0,409 s | 2,649 ms | 2,930 ms |
| Kopie mobjectów i transformacja | 1,027 s | 6,752 ms | 7,791 ms |

Samo rysowanie dziecka, 150 klatek: **0,124 s**. Dane maszynowe:
`.tmp/f11c-gl-child/draw-result.json`. Pomiary ostatniego z dwóch przebiegów, bez progu
wydajności. Nie porównywać bezpośrednio z CE 4,4 / 2,0 s: tam mierzono render
animowanego gospodarza i dziecka, tu wyizolowano koszt rysowania.
Pełny pomiar z animacją i writerem zapisze `gate.py` po uruchomieniu przez Claude.

## Implementacja i transfer GL

`StepAdapter` jest mixinem podklasy klasy autora. Nie nadpisuje `play()`,
`wait()` ani `wait_until()`: ManimGL wykonuje swoje pętle. `update_frame(dt)`
aktualizuje `Scene.time` i updatery, bez `camera.capture`; `emit_frame()` oddaje
sterowanie do gospodarza. `get_time_progression` zachowuje próbkowanie GL,
ale usuwa zależność od opisu postępu writera. `pre_play/post_play` nie otwierają
plików. `run()` dziecka jest zabroniony, więc nie ma zagnieżdżonego renderu.

Konstruktor `Scene` zawsze tworzy kamerę i `SceneFileWriter`. Podklasa odtwarza
potrzebny stan inicjalizacji 1.7.2, pomijając writer. To jawnie wersjonowany PoC,
nie uniwersalny konstruktor wszystkich klas scen. `WriterlessScene` w MRO za
klasą autora zapewnia bezpieczne `super().tear_down()` bez kończenia writera.
Konfiguracja kamery pochodzi z konfiguracji GL i klasy dziecka; fps, rozdzielczość
i alfa są narzucone przez widok. Ramka kamery dziecka nie jest zastępowana ramką
gospodarza.

`SharedCamera.init_context` używa `host.camera.ctx`; `Camera.init_fbo` tworzy
w nim własne FBO i załączniki. Nie powstaje drugi kontekst systemowy ani okno.
W drodze GPU kamera rysuje do własnej tekstury RGBA, a `FrameTexture` dodaje ją
do `ShaderWrapper` przez `add_texture`. Nie ma pliku pierwszej klatki, odczytu
CPU, kopiowania tekstury ani wywołania `Camera.get_texture()`.
W drodze CPU `Framebuffer.read(components=4)` pobiera RGBA8, a `Texture.write`
wgrywa bajty do osobnej tekstury gospodarza. W obu drogach UV uwzględnia dolny
początek współrzędnych FBO.

Przed rysowaniem zachowywane są FBO, viewport, włączenie blend/depth/clip/scissor,
funkcje i równania blendowania. `finally` przywraca ten stan. Nie zmieniamy
kontekstu; nie potrzeba systemowego make-current pomiędzy dzieckiem a gospodarzem.
Następne wrappery Manima samodzielnie wiążą własne tekstury i VAO.
`DrawBridge` współpracuje z istniejącym grupowaniem `assemble_render_groups`:
samo nadpisanie `Mobject.render()` widoku nie wystarczyłoby, bo gospodarz renderuje
grupy wrapperów. Zaczepienie jest lokalne, bez podmiany metod Manima.

Droga wektorowa kopiuje aktualne mobjecty dziecka, usuwa updatery kopii,
odejmuje środek kamery dziecka, skaluje według wysokości ramki i przesuwa
do środka widoku. Rysuje kopie z uniformami kamery gospodarza. Nie odkształca
oryginałów dziecka. Jest ostrzejsza przy powiększeniu, ale droższa w tym PoC;
nie przycina geometrii do prostokąta kamery dziecka. Droga GPU zachowuje clipping
kamery i dlatego jest lepszą podstawą wspólnego API.

## Zegar, RNG i zamykanie

Pierwsza próbka to `t=1/fps`, bez emitowania dodatkowego stanu t=0. Odcinki
niecałkowite w klatkach kończą się na pierwszej pełnej klatce po czasie zadanym,
jak w GL; kolejne animacje nie zerują `Scene.time`. Zakończenie `construct`
nie usuwa ostatniego obrazu. Ponowne `advance` dla tego samego czasu gospodarza
nie przełącza greenleta. `ChildView.update` wykonuje krok także przy zawieszeniu
updaterów przez animację ramki; kopie ramki używane przez animację nie krokują.

Stan `random` i `numpy.random` jest przechwytywany po konstrukcji dziecka,
przywracany przed każdym przełączeniem i zachowywany po nim. Stan gospodarza
jest przywracany w `finally`, również przy wyjątku i zamykaniu. Test porównuje
go przed/po kroku oraz sekwencję losowań dziecka przy różnej liczbie losowań
gospodarza między klatkami.

Właścicielem greenleta i zasobów jest widok. `close()` jest jawne i idempotentne;
rzuca `GreenletExit` do zawieszonego dziecka, zwalnia VBO/VAO wrapperów i własne
FBO, tekstury oraz depth renderbuffer. Test pyta GL o istnienie identyfikatorów
załączników po zwolnieniu. Programy shaderów i współdzielony fill canvas Manima
pozostają zasobami kontekstu gospodarza; widok nie może ich zwolnić innym obiektom.

Punkty zaczepienia: podklasa gospodarza `ChildHost.tear_down()` zamyka widoki
**przed** `Scene.tear_down()` (zanim zniknie ewentualne okno/kontekst);
`ChildHost.run()` ma dodatkowe `finally` dla wyjątków i przerwania przed teardown;
`ChildHost.remove()` zamyka usuwany widok, także zawarty w grupie.
Nie opieramy sprzątania na GC. Integracja pakietowa musi zapewnić te punkty
zaczepienia także dla gospodarza przekazanego jako zwykła `Scene`; obecny PoC
wymaga jawnej podklasy gospodarza.

## Dowody przygotowane w gate.py

| Kryterium PLAN | Test / granica dowodu |
| --- | --- |
| 1 | Dwa play, wait, liczba kroków względem czasu; brak atrybutu writera |
| 2 | Centroid czerwonych pikseli w 5 klatkach filmu gospodarza względem analitycznej trajektorii; tolerancja 4 px |
| 3 | Przesunięcie i skala ramki podczas play gospodarza; piksel pustego obszaru ma kolor tła |
| 4 | wait_until na host.time≥2,5; tolerancja jednej klatki |
| 5 | Kolejne czasy co 1/30, niecałkowite długości play, suma updatera dt, podwójne advance |
| 6 | Stan RNG gospodarza i powtarzalne sekwencje dziecka dla różnych losowań gospodarza |
| 7 | Koniec, wyjątek setup/construct/tear_down, remove i przerwanie hosta w wait_until; task.dead i glIs* |
| 8 | Host.wait po trzech sekundach, praca dziecka w wait, finalny obraz w próbce 140 |
| 9 | Konfiguracja kamery klasy dziecka zachowana w kodzie; test sprawdza przezroczystą alfę tła |
| 10 | CE cache nie dotyczy GL; wymaga osobnego wdrożenia CE |
| 11 | Pełne czasy gospodarza i dziecka w gate; wykonane tutaj czasy samych dróg GL osobno powyżej |
| 12 | README eksperymentu gotowe; README docelowego pakietu poza zakresem, jawny FAIL nie blokuje bramki |

Wszystkie testy pełnego adaptera **niewykonane** w tym środowisku. PASS testu
rysowania nie podnosi automatycznie statusów pełnej bramki. Kryterium 9 nie ma
jeszcze osobnego testu nietypowego kadru. Kryterium 7 nie obejmuje własnego
konstruktora dziecka ani uporczywego przechwytywania GreenletExit przez autora.

## Co zmienić względem CE F6b dla ChildView(host, child_class, *, height)

1. Schować Stepper w widoku i nadać mu jawne close; nie eksportować dwóch obiektów.
   Wspólny kontrakt czasu i RNG, oddzielne mixiny silników, bez importu CE w GL.
2. CE musi aktualizować renderer.time, zachować pełny stan RNG dziecka i obsłużyć
   niecałkowite długości animacji. F6b zmieniał tylko własny licznik i przywracał
   RNG gospodarza, bez niezależnego zapisu RNG dziecka.
3. Zachować kamerę i konfigurację klasy dziecka; w CE nie tworzyć co klatkę nowej
   domyślnej Camera. GL potrzebuje kamery ze wspólnym kontekstem i osobnymi FBO.
4. Zegar widoku działa także podczas host.wait i animacji samego widoku.
   Nie dodawać osobnego osieroconego content do host.mobjects; tutaj treść jest
   rysowana przez wrapper ramki.
5. Zapewnić zaczepy usunięcia i końca renderu dla zwykłego gospodarza oraz wyjątki
   wszystkich faz. CE wyłącza cache gospodarza raz z ostrzeżeniem (kryterium 10).
6. Przed API produkcyjnym rozwiązać inicjalizację klas z własnym __init__ i objąć
   testami konfigurację kadru oraz krawędzie półprzezroczystych mobjectów.

Pozostałe ograniczenia D52 obowiązują: kooperacyjny kod między play blokuje,
nieruchoma kamera dziecka, bez dźwięku, sekcji i zagnieżdżonych ChildView.
Obrót ramki i 3D nie są dowiedzione; aktualny transfer obsługuje przesunięcie
i skalę. Dzielenie kontekstu wymaga zgodnej konfiguracji GL gospodarza i dziecka.

## Polecenia i blokada środowiska

Wykonana kontrola rysowania (bez greenlet):

```powershell
& D:/Programming/Python/manim/manim-cue/.venv/Scripts/python.exe experiments/f11c_gl_child/draw_check.py
```

Pełna bramka do uruchomienia przez Claude z katalogu worktree:

```powershell
$env:UV_CACHE_DIR = "$PWD/.tmp/uv-cache"
uv run --no-sync --project D:/Programming/Python/manim/manim-cue --with greenlet python experiments/f11c_gl_child/gate.py
```

`--no-sync` zapobiega synchronizacji projektowego `.venv`; dodatkowy greenlet
jest w środowisku uv w cache. Pierwsza próba bez przekierowania cache:
`Access is denied` dla `.../uv/cache/sdists-v9/.git`. Druga, z cache w worktree:
`Failed to fetch https://pypi.org/simple/greenlet/`, Winsock **10013**
(sandbox blokuje połączenie). Interpreter projektu potwierdził
`ModuleNotFoundError: No module named 'greenlet'`.

Pierwotny import GL blokował globalny cache SQLite (`unable to open database
file`); lokalny plik konfiguracji generowany przez skrypty rozwiązał ten problem.
Po tym kroku faktyczny kontekst NVIDIA działał. Nie ma potrzeby odblokowywać
okna ani instalować pakietu w `.venv`. Pliki wynikowe i cache są w `.tmp`.
Sprawdzono składnię plików Python; brak pełnych pomiarów animacji i cyklu życia
pozostaje najważniejszym ryzykiem odbioru.

## Uruchomienie bramki przez Claude (2026-11-06)

Polecenie z sekcji wyżej (greenlet przez `uv run --with`, poza `.venv`), RTX 4060.
Pierwszy przebieg: kryterium 2 FAIL we wszystkich trzech drogach przy błędzie 35–95 px —
**błąd wyroczni, nie renderu**: `Circle` w manimgl ma domyślnie czerwony obrys, więc maska
koloru kwadratu łapała 19 znaczników. Ręczne wyliczenie dla klatki 30 (t = 1,0 s, skala ramki
0,45, środek przesunięty o (⅓, ⅓)) daje (791, 348) — dokładnie położenie kwadratu na obrazie.
Poprawka: `stroke_width=0` znaczników (`gate.py`). Drugi przebieg: **status PASS**, kryteria
1–11 PASS, 12 (README pakietu) poza zakresem bramki.

| Droga | błąd położenia [px] | klatka śr. [ms] | p95 [ms] | gospodarz 5 s [s] |
|---|---|---|---|---|
| gpu (wspólna tekstura) | 0,66–0,84 | 1,17 | 1,72 | 0,77 |
| cpu (GPU→CPU→GPU) | 0,66–0,84 | 4,47 | 9,21 | 1,27 |
| vector (kopie mobjectów) | 0,54–0,79 | 8,27 | 9,17 | 1,67 |

Samo dziecko: 0,52 s. Cykl życia (`setup`, `construct`, `tear_down`, usunięcie widoku,
przerwanie): PASS. **Werdykt: wykonalne bez łatania Manima; droga gpu.**

**Odstępstwo od D52 do rozstrzygnięcia w 11c:** PoC wymaga gospodarza dziedziczącego po
`ChildHost` (haki `run`/`tear_down`/`remove` i lista `child_views`). D52 zakłada zwykłą scenę
gospodarza — patrz PLAN 11c.

## Implementacja 11c w `manim-sceneview` (2026-11-06)

Codex (24 min, worktree `f11c-childview`), przegląd, uruchomienie i commit Claude:
`manim-sceneview` `ae30c73` na `main`, wypchnięte na GitHub.

**Pliki:** `src/manimsceneview/child_view.py` (fabryka `ChildView(host, child_class, *,
height=4.0)`, `ChildState` — właściciel greenleta, osobne stany `random`/`numpy.random`,
rejestracja na gospodarzu), `_child_ce.py` (kamera Cairo dziecka → `ImageMobject` o stałej
tożsamości, krok `1/fps` gospodarza, cache CE wyłączony z jednym ostrzeżeniem i przywracany
po renderze), `_child_gl.py` (droga gpu z bramki: `SharedCamera` z własnym FBO w kontekście
gospodarza, tekstura próbkowana bez odczytu CPU, przywracanie FBO/viewport/blend/depth;
bez `ChildHost`), testy `tests/test_child_view.py` + `tests/scenes/child_view_{cases,ce,gl}.py`,
`benchmarks/child_view.py`, sekcja ChildView w README (EN).

**Punkty zaczepienia (CE i GL tak samo):** gospodarz to zwykła `Scene`. ChildView owija na
instancji `add`, `remove`, `tear_down` oraz przyszłe `render`/`run` (wywołując oryginały,
także nadpisane w podklasie). Odstępstwo ponad rozstrzygnięcie API: CE `Scene.render` i GL
`Scene.run` pomijają `tear_down` przy wyjątku gospodarza, a trwającego renderu nie da się
owinąć — `watch_render_exit` ustawia lokalny `f_trace` tylko na ramce `render`/`run`
(zdarzenie `return`, bez zdarzeń linii) i łańcuchuje wcześniejszy tracer; cProfile nietknięty
(osobny test). Koszt zmierzony przez Claude: CE 720p30 5 s gospodarz 3,10 s z zaczepem wobec
2,99 s bez (≈3%). Manim niełatany.

**Wyniki (Claude, RTX 4060, CPython 3.13, CE 0.22.1, GL 1.7.2):** `pytest -q -ra` —
**50 passed** (36 ChildView: kryteria 1–10 i 12 osobno CE i GL, 7 przypadków cyklu życia na
silnik, walidacja fabryki, zachowanie trace/profilera; 14 SceneView); ruff check/format czyste.
Przykład z README wyrenderowany natywnie w CE i GL — klatki zgodne (ruch kwadratu, skala
i przesunięcie widoku, przezroczystość).

| Kryterium | CE | GL |
|---|---|---|
| 1 kroki bez plików | 44 = 15 × 2,93 s | 87 = 30 × 2,9 s |
| 2 piksele przy ruchu gospodarza | <4 px | <4 px |
| 3 ramka, przezroczystość | PASS | PASS |
| 4 `wait_until` | 2,533 s dla progu 2,5 (±1/15) | 2,533 s (±1/30) |
| 5 zegar, `dt`, brak podwójnego kroku | PASS | PASS |
| 6 RNG | PASS | PASS |
| 7 cykl życia (setup/construct/tear_down/remove/interrupt/unfinished/host_error) | 7 PASS | 7 PASS + zwolnione tekstury/FBO |
| 8 `host.wait()` i obraz końcowy | PASS | PASS |
| 9 kamera z konfiguracji dziecka | PASS | PASS |
| 10 cache | wyłączony, 1 ostrzeżenie, brak cache hit | n/d (brak cache CE), brak cache hit |
| 11 pomiar 720p30 5 s, 20 mobjectów: gospodarz / samo dziecko | 3,86 / 1,52 s | 2,38 / 2,23 s |
| 12 README | PASS | PASS |

**Ograniczenia (README):** kooperacja na jednym wątku; stała kamera dziecka (bez
`MovingCameraScene`, `ThreeDScene`, ruchu ramki GL); bez dźwięku, sekcji i zagnieżdżania;
CE renderuje dziecko w początkowej rozdzielczości widoku; GL związany z API 1.7.2.
Okna interaktywnego (`manimgl` bez `-w`) nie sprawdzano.
