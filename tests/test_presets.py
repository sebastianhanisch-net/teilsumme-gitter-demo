"""Voreinstellungen: Vollständigkeit, gültige Werte, Standard = Standardeinstellungen, Adresszeile; und das Ergebnis der Abstimmung (daten/tsg_voreinstellungen.json)."""

import json
from pathlib import Path

import pytest

import tsg_constants as C
import tsg_evaluation as ev
import tsg_presets as P

DATEI = Path(__file__).resolve().parent.parent / "daten" / "tsg_voreinstellungen.json"


def test_every_preset_has_help_and_all_keys():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) == set(P.PRESET_KEYS), name
        assert C.PRESET_HELP[name]


def test_preset_values_are_inside_the_slider_bounds_and_the_choice_lists():
    for name, p in C.PRESETS.items():
        assert C.N1_MIN <= p["n1"] <= C.N1_MAX and C.M1_MIN <= p["m1"] <= C.M1_MAX, name
        assert C.DICHTEN_MIN <= len(p["dichten"]) <= C.DICHTEN_MAX and set(p["dichten"]) <= set(C.DICHTE_WAHL), name
        assert p["delta"] in C.DELTA_WAHL and p["d5"] in C.D5_WAHL, name
        assert C.N4_MIN <= p["n4"] <= C.N4_MAX and C.B4_MIN <= p["b4"] <= C.B4_MAX and C.M4_MIN <= p["m4"] <= C.M4_MAX, name
        assert C.N5_MIN <= p["n5"] <= C.N5_MAX and C.M5_MIN <= p["m5"] <= C.M5_MAX and 0 <= p["seed"] <= C.SEED_MAX, name
        assert p["seed"] == C.DEFAULT_SEED, name         # die Voreinstellungen sind im Standard-Zufalls-Seed abgestimmt


def test_default_preset_equals_the_default_settings():
    standard = next(iter(C.PRESETS))
    assert ev.settings_aus_preset(standard) == ev.Settings()


def test_setting_specs_cover_every_preset_key():
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)


def test_slider_step_values_of_the_presets_fit_the_step():
    for name, p in C.PRESETS.items():
        assert p["m4"] % 10 == 0 and p["m5"] % 10 == 0, name      # die Regler m4 und m5 haben Schritt 10


def test_default_values_of_the_specs_are_the_constants():
    d = {k: s.default for k, s in P.SETTING_SPECS.items()}
    assert d["n1_slider"] == C.DEFAULT_N1 and d["dichten_multi"] == list(C.DEFAULT_DICHTEN) and d["delta_select"] == C.DEFAULT_DELTA and d["seed_input"] == C.DEFAULT_SEED


# ----------------------------------------------------------------------------------------------- Adresszeile
def test_dichten_text_hin_und_zurueck_und_unbekannte_werte_fallen_weg():
    assert P._dichten_aus_text("0.5,0.8,1.2") == [0.5, 0.8, 1.2]
    assert P._dichten_aus_text("1.2, 0.5") == [0.5, 1.2]                       # sortiert
    assert P._dichten_aus_text("0.5,0.55,9") == [0.5]                          # nicht wählbare Werte fallen weg
    assert P._dichten_aus_text("0.3,0.4,0.5,0.6,0.7") == [0.3, 0.4, 0.5, 0.6]  # höchstens vier
    assert P._dichten_aus_text("") == []
    assert P._dichten_zu_text([1.2, 0.5]) == "0.5,1.2"
    with pytest.raises(ValueError):
        P._dichten_aus_text("abc")


def test_begrenze_klemmt_zahlen_und_prueft_auswahllisten():
    s = P.SETTING_SPECS
    assert P._begrenze(s["n1_slider"], 5) == C.N1_MIN and P._begrenze(s["n1_slider"], 500) == C.N1_MAX and P._begrenze(s["n1_slider"], 25) == 25
    assert P._begrenze(s["delta_select"], 0.9) == 0.9 and P._begrenze(s["delta_select"], 0.5) is None
    assert P._begrenze(s["dichten_multi"], []) is None and P._begrenze(s["dichten_multi"], [0.5, 0.8]) == [0.5, 0.8]
    assert P._begrenze(s["seed_input"], -4) == 0


def test_gleich_vergleicht_listen_ohne_reihenfolge():
    assert P.SETTING_SPECS["dichten_multi"].gleich([0.8, 0.5], [0.5, 0.8]) and not P.SETTING_SPECS["dichten_multi"].gleich([0.5], [0.5, 0.8])
    assert P.SETTING_SPECS["n1_slider"].gleich(30, 30) and not P.SETTING_SPECS["n1_slider"].gleich(30, 31)


# ----------------------------------------------------------------------------------------------- Ergebnis der Abstimmung
@pytest.mark.skipif(not DATEI.exists(), reason="tools/tsg_preset_seeds.py noch nicht gelaufen")
def test_jede_voreinstellung_ist_abgestimmt_und_bestaetigt():
    daten = json.loads(DATEI.read_text(encoding="utf-8"))
    assert set(daten) == {"V1", "V2", "V3", "V4", "V5", "V6"}
    namen = [C.V1, C.V2, C.V3, C.V4, C.V5, C.V6]
    for kurz, name in zip(sorted(daten), namen):
        e = daten[kurz]
        assert e["name"] == name and name in C.PRESETS
        assert e["standard_9001"] is True and e["mess_seeds_treffer"] >= 18 and e["mess_seeds"] == 20 and e["bestaetigt"] is True, kurz
