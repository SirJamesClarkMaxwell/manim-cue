# Bramka 11c-G — GL ChildView

Eksperyment dla manimgl **1.7.2**, nie kod pakietu. Nie modyfikuje Manima.
`adapter.py` zawiera adapter, `gate.py` renderuje gospodarzy bez okna, sprawdza
piksele i zapisuje JSON. Wyniki, filmy MP4, konfiguracja cache i próbki PNG
powstają wyłącznie w `.tmp/f11c-gl-child/` w tym worktree.

Z PowerShell w katalogu worktree:

```powershell
$env:UV_CACHE_DIR = "$PWD/.tmp/uv-cache"
uv run --no-sync --project D:/Programming/Python/manim/manim-cue --with greenlet python experiments/f11c_gl_child/gate.py
```

`--no-sync` jest celowe: nie synchronizować i nie zmieniać projektowego `.venv`.
`uv` używa wskazanego projektu i jego interpretera bazowego
`D:/Programming/Python/manim/manim-cue/.venv/Scripts/python.exe`, a `greenlet`
dodaje do osobnego środowiska w cache. Nie uruchamiać `uv sync` ani `pip install`.
Pierwsze uruchomienie wymaga sieci lub gotowego cache uv z greenlet.

Kod wyjścia 0 oznacza zaliczenie testów bramki; 1 oznacza FAIL lub brak możliwości
wykonania. JSON rozróżnia testy wykonane i niewykonane (`reason: not executed`).
Kryterium 12 oznaczone FAIL dotyczy README docelowego pakietu poza zakresem PoC;
nie uczestniczy w zbiorczym wyniku bramki. Kryterium 10 dotyczy wyłącznie CE.

Kontrola samego rysowania bez greenlet (nie zastępuje bramki):

```powershell
& D:/Programming/Python/manim/manim-cue/.venv/Scripts/python.exe experiments/f11c_gl_child/draw_check.py
```

Przykład po stronie gospodarza GL:

```python
class Host(ChildHost):
    def construct(self):
        view = self.add_child(Child, height=4, route="gpu")
        self.play(view.animate.scale(0.7).shift(RIGHT), run_time=3)
        self.wait(2)
```

`Child` dziedziczy po zwykłej `manimlib.Scene`: dwa `play()`, `wait()`,
`wait_until(lambda: self.host.time >= 2.5)`, updater `dt` i odczyt `self.time`
są pokazane w `gate.py`. Autor dziecka nie wywołuje adaptera.

Drogi: `gpu` — FBO dziecka jako tekstura gospodarza, `cpu` — odczyt RGBA8
i zapis do osobnej tekstury, `vector` — kopie mobjectów po przesunięciu i skali.
Wszystkie mają jedną klatkę dziecka na klatkę gospodarza. Początkowy stan
konstrukcji nie jest emitowany jako osobna klatka; pierwsza próbka ma t=1/fps.
Każdy odcinek o czasie niecałkowitym w klatkach zaokrągla się w górę,
zgodnie z pętlami GL. Stan końcowy pozostaje do usunięcia widoku.

Ograniczenia: nieruchoma kamera dziecka, tylko przesunięcie i skala ramki,
bez własnego `__init__` dziecka, bez dźwięku, sekcji i zagnieżdżonych ChildView.
Kod między `play()` blokuje gospodarza. Eksperyment
wymaga gospodarza `ChildHost`; zwykła `Scene` nie zapewni zamknięcia widoków.
Szczegóły, stan weryfikacji i ryzyka: `reports/REPORT-11c.md`.
