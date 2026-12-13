"""End-to-end Smoke-Test via Streamlits offiziellem AppTest-Framework: laedt app.py mit den
Standardeinstellungen, klickt jeden Preset-Button und faehrt jeden Slider an seine Grenzen und prueft, dass
kein Python-Fehler auftritt - insbesondere `streamlit.errors.StreamlitDuplicateElementId` (mehrere
st.plotly_chart-Aufrufe ohne eindeutiges key= koennen zufaellig identischen Inhalt rendern und kollidieren)
und `StreamlitAPIException` bei Slidern mit berechneten Grenzen (min == max)."""

import os

from streamlit.testing.v1 import AppTest

APP_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))  # unter Last (parallele Läufe) reichen 180 s nicht immer; Umgebungsvariable zum Anpassen
AUTOPLAY_MARKER = "\u25b6"  # Auto-Play-Buttons (Animation mit sleep) im Smoke-Test auslassen


def _fresh_app() -> AppTest:
    at = AppTest.from_file(APP_PATH)
    at.run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    return at


def test_app_loads_without_exception():
    _fresh_app()


def test_every_button_click_does_not_raise():
    labels = [b.label for b in _fresh_app().button]
    assert labels, "keine Buttons gefunden"
    for index, label in enumerate(labels):
        if AUTOPLAY_MARKER in label:
            continue
        at = _fresh_app()
        at.button[index].click().run(timeout=TIMEOUT)
        assert not at.exception, (label, [str(e) for e in at.exception])


def test_every_slider_at_its_min_and_max_does_not_raise():
    labels = [s.label for s in _fresh_app().slider]
    assert labels, "keine Slider gefunden"
    for index, label in enumerate(labels):
        for edge in ("min", "max"):
            at = _fresh_app()
            slider = at.slider[index]
            value = slider.min if edge == "min" else slider.max
            if isinstance(slider.value, int):
                value = int(value)
            slider.set_value(value).run(timeout=TIMEOUT)
            assert not at.exception, (label, edge, [str(e) for e in at.exception])


# ----------------------------------------------------------------------------------------------- Ergänzungen dieser Demo (Auswahllisten, Mehrfachauswahl, Urteile)
def test_every_selectbox_and_radio_option_does_not_raise():
    start = _fresh_app()
    for index, box in enumerate(start.selectbox):
        for option in box.options:
            at = _fresh_app()
            at.selectbox[index].set_value(float(option)).run(timeout=TIMEOUT)             # alle Auswahllisten dieser Seite sind Zahlen
            assert not at.exception, (box.label, option, [str(e) for e in at.exception])
    for index, radio in enumerate(start.radio):
        for option in radio.options:
            at = _fresh_app()
            at.radio[index].set_value(int(option)).run(timeout=TIMEOUT)
            assert not at.exception, (radio.label, option, [str(e) for e in at.exception])


def test_multiselect_with_one_two_and_four_densities():
    at = _fresh_app()
    at.sidebar.multiselect(key="dichten_multi").set_value([0.5]).run(timeout=TIMEOUT)
    assert not at.exception and any("mindestens zwei Dichten" in w.value for w in at.warning)          # eine Dichte: Hinweis statt Rechnung
    for wahl in ([0.5, 1.25], [0.3, 0.5, 0.8, 1.2]):
        at = _fresh_app()
        at.sidebar.multiselect(key="dichten_multi").set_value(wahl).run(timeout=TIMEOUT)
        assert not at.exception, [str(e) for e in at.exception]
        assert not any("mindestens zwei Dichten" in w.value for w in at.warning)


def test_the_default_page_shows_one_verdict_per_live_experiment():
    at = _fresh_app()
    texte = [i.value for i in at.info] + [s.value for s in at.success] + [w.value for w in at.warning]
    assert any("kippt" in t or "liegt schon bei" in t for t in texte)                    # Experiment 1: Kippstelle
    assert any(t.startswith(("CJLOSS besser", "LO besser", "Kein Unterschied", "Beide")) for t in texte)
    assert any("Karmarkar" in t or "KK besser" in t or "Greedy besser" in t for t in texte)      # Experiment 4
    assert any("halbe Summe" in t or "CJLOSS nicht anwendbar" in t or "LO besser" in t or "CJLOSS besser" in t or "Beide Gitter finden nichts" in t for t in texte)
    assert len(at.get("plotly_chart")) >= 6                                                      # Kipp, d50, Kurven, KK, κ, Halbsumme
