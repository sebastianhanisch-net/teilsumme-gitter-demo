"""Texte der Seite: Zahlenformat, Verbotslisten des Plans („Nicht schreiben“), Sätze aus den Tabellen. Keine Zahl steht hier doppelt, die Belege der README-Zahlen stehen in test_claims.py."""

import re

import pytest

import tsg_evaluation as ev
import tsg_tabellen as T
import tsg_texte as TX


def test_zahl_und_gross_formate():
    assert TX.zahl(0.5) == "0,50" and TX.zahl(1.25, 3) == "1,250"
    assert TX.gross(0) == "0" and TX.gross(7004) == "7.004" and TX.gross(4.155e9) == "4,155e9" and TX.gross(1.9e-6) == "1,900e-6"
    assert TX.gross(0.5) == "0,500" and TX.gross(12) == "12"


def test_bereich_text_und_kein_d50():
    assert TX.bereich(None) == "kein d50 im Raster"
    assert TX.bereich((0.9, 0.887, 0.875, 0.918)) == "0,887 [0,875; 0,918]"


def test_haupt_und_randzeilen_zusammen_alle_n():
    assert sorted(TX.haupt_ns() + TX.rand_ns()) == T.ns_gitter() and not set(TX.haupt_ns()) & set(TX.rand_ns())


def test_texte_enthalten_keine_verbotenen_formulierungen():
    """Plan, „Nicht schreiben“, und die Wortregeln des Nutzers (kein „trägt/tragen“, kein „Schwanz“, kein „Saatwert“)."""
    alle = " ".join([TX.einleitung(), TX.kernbotschaft(), TX.so_funktioniert(), TX.handbeispiel_text(), TX.e2_unterschrift(T.gitter()), " ".join(TX.d50_urteile()), TX.paar_urteil(),
                     TX.e3_unterschrift(), " ".join(TX.kosten_urteile()), TX.kappa_urteil(), TX.halb_urteil(), TX.grenzen_tabelle(), TX.annahmen_text(), TX.mathe_text()])
    verboten = ["LLL löst bis Dichte 0,94", "gegen 1 wandert", "nicht monoton", "LLL löst Partition", "findet auf ungerader Summe nichts", "schwerer als unkorreliert",
                "Schwanz", "Saatwert", "Optimum"]
    for v in verboten:
        assert v not in alle, v
    assert not re.search(r"\btr(ä|a)g(t|en)\b", alle), "„trägt/tragen“ vermeiden"
    assert "Zufalls-Seed" in alle and not re.search(r"(?<!Zufalls-)Seed", alle)


def test_kernbotschaft_nennt_schwellen_nur_mit_grenzwert_und_loeser():
    t = TX.kernbotschaft()
    assert "0,6463" in t and "0,9408" in t and "im Grenzwert großer n" in t and "Löser für kürzeste Gittervektoren" in t


def test_literaturabschnitt_nennt_lesestufen_und_originalpruefung():
    t = TX.mathe_text()
    assert "vor Veröffentlichung am Original prüfen" in t and "Stufe S" in t and "Stufe K/S" in t and "Stufe T" in t and "2408.16108" in t
    assert t.count("$$") % 2 == 0 and t.count("$$") // 2 == 5          # je Display-Gleichung ein eigener $$-Block


def test_grenzen_tabelle_hat_drei_spalten_je_zeile():
    zeilen = [z for z in TX.grenzen_tabelle().splitlines() if z.startswith("|")]
    assert len(zeilen) >= 8 and all(z.count("|") == 4 for z in zeilen)


def test_kk_tabelle_und_gitter_tabelle_haben_stabile_spalten():
    a4 = ev.analysiere_kk(ev.Settings(n4=12, b4=10, m4=50))
    z = TX.kk_tabelle(a4)
    assert [r["Verfahren"] for r in z][:3] == ["Greedy", "Karmarkar–Karp", "exakt"] and len(z) == 5
    a4b = ev.analysiere_kk(ev.Settings(n4=60, b4=20, m4=50))
    assert len(TX.kk_tabelle(a4b)) == 3
    a1 = ev.analysiere_gitter(ev.Settings(n1=10, dichten=(0.5, 1.0), m1=8))
    t = TX.gitter_tabelle(a1)
    assert len(t) == 2 and all("von 8" in r["CJLOSS eingesetzte"] for r in t) and all(r["genau eine Lösung"].endswith("von 8") for r in t)
    a1b = ev.analysiere_gitter(ev.Settings(n1=35, dichten=(0.3, 0.4), m1=8))
    assert all(r["genau eine Lösung"] == "nicht gezählt" for r in TX.gitter_tabelle(a1b))


def test_gegenfall_saetze_nur_oberhalb_d_gleich_1_und_nennen_beide_zahlen():
    a = ev.analysiere_gitter(ev.Settings(n1=20, dichten=(0.5, 1.25, 1.5), m1=20))
    saetze = TX.gegenfall_saetze(a)
    for s in saetze:
        assert "d = 0,5" not in s
    a2 = ev.analysiere_gitter(ev.Settings(n1=10, dichten=(0.3, 0.5), m1=8))
    assert TX.gegenfall_saetze(a2) == []


def test_kk_unterschrift_sagt_ob_exakt_mitgerechnet_wurde():
    s = ev.Settings(n4=20, b4=12, m4=50)
    assert "Exakt (Meet-in-the-middle) mitgerechnet" in TX.kk_unterschrift(s, ev.analysiere_kk(s))
    s2 = ev.Settings(n4=40, b4=12, m4=50)
    assert "Exakt nicht live" in TX.kk_unterschrift(s2, ev.analysiere_kk(s2))


def test_halb_unterschrift_nennt_geraden_als_nicht_gemessen():
    s = ev.Settings(n5=12, d5=1.0, m5=30)
    t = TX.halb_unterschrift(s, ev.analysiere_halb(s))
    assert "nicht gemessen" in t and "nicht „gescheitert“" in t
