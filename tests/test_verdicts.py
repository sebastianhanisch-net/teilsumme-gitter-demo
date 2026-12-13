"""Verdikte an von Hand gesetzten Werten (DEMO-PLAYBOOK §12): jede Funktion in jedem Fall (besser, schlechter, Gleichstand, kein Effekt, Rauschen, leer),
jede Schwelle an ihrer Grenze und jede im Text genannte Zahl."""

import math

import pytest

import tsg_verdikt as V


# ----------------------------------------------------------------------------------------------- Hilfsfunktionen
def test_wilson_bekannte_werte_und_grenzen():
    assert V.wilson(0, 0) == (0.0, 1.0)
    lo, hi = V.wilson(10, 20)
    assert lo < 0.5 < hi and lo == pytest.approx(1 - hi)                 # symmetrisch um 1/2
    assert V.wilson(0, 20)[0] == pytest.approx(0.0, abs=1e-12) and V.wilson(20, 20)[1] == pytest.approx(1.0)
    assert 0 < V.wilson(0, 20)[1] < 0.2 and 0.8 < V.wilson(20, 20)[0] < 1
    # Handrechnung k = 8, m = 20, z = 1,2816: Mitte (0,4 + z²/40) / (1 + z²/20), halbe Breite
    z = 1.2816
    mitte = (0.4 + z * z / 40) / (1 + z * z / 20)
    halb = z * math.sqrt(0.4 * 0.6 / 20 + z * z / 1600) / (1 + z * z / 20)
    assert V.wilson(8, 20) == pytest.approx((mitte - halb, mitte + halb))


def test_vorzeichen_p_von_hand():
    assert V.vorzeichen_p(0, 0) == 1.0
    assert V.vorzeichen_p(5, 5) == 1.0                                   # gleich viele: kein Unterschied
    assert V.vorzeichen_p(0, 5) == V.vorzeichen_p(5, 0) == pytest.approx(2 / 32)
    assert V.vorzeichen_p(1, 9) == pytest.approx(2 * (1 + 10) / 1024)
    assert V.vorzeichen_p(0, 4) == pytest.approx(2 / 16) and V.vorzeichen_p(0, 6) == pytest.approx(2 / 64)
    assert V.vorzeichen_p(0, 6) < V.P_SCHWELLE <= V.vorzeichen_p(0, 5)           # Schwelle: 6 gegen 0 ja, 5 gegen 0 nein


# ----------------------------------------------------------------------------------------------- wo_kippt
def test_wo_kippt_zwischen_zwei_dichten():
    idx, text, unsicher, wieder = V.wo_kippt([0.5, 0.8, 1.2], [20, 5, 0], 20)
    assert idx == 1 and wieder is None and not unsicher
    assert text == "kippt zwischen d = 0,50 (20 von 20) und d = 0,80 (5 von 20)"


def test_wo_kippt_nie_und_schon_am_anfang():
    idx, text, unsicher, wieder = V.wo_kippt([0.3, 0.4, 0.5], [20, 20, 19], 20)
    assert idx is None and not unsicher and wieder is None
    assert text == "kippt im gewählten Bereich (bis d = 0,50) nicht (kleinste Quote 0,95)"
    idx, text, _, _ = V.wo_kippt([0.8, 1.2], [3, 0], 20)
    assert idx == 0 and text == "liegt schon bei d = 0,80 unter 0,5 (3 von 20)"


def test_wo_kippt_grenzfall_genau_die_haelfte_ist_nicht_darunter():
    assert V.wo_kippt([0.5, 0.8], [10, 10], 20)[0] is None            # 0,5 ist nicht unter 0,5
    assert V.wo_kippt([0.5, 0.8], [10, 9], 20)[0] == 1


def test_wo_kippt_unsicher_bei_wilson_bereich_um_die_haelfte():
    idx, text, unsicher, _ = V.wo_kippt([0.5, 0.8], [20, 9], 20)
    assert idx == 1 and unsicher and text.endswith("bei dieser Instanzzahl nicht sicher unter oder über 0,5")
    assert not V.wo_kippt([0.5, 0.8], [200, 40], 200)[2]               # mit vielen Instanzen sicher


def test_wo_kippt_wiederanstieg_wird_genannt():
    idx, text, _, wieder = V.wo_kippt([0.5, 0.8, 1.2, 1.5], [20, 4, 3, 15], 20)
    assert idx == 1 and wieder == 1.5 and "steigt bei d = 1,50 wieder auf mindestens 0,5 (nicht glatt)" in text


# ----------------------------------------------------------------------------------------------- verdikt_vergleich
def test_vergleich_cjloss_besser():
    v = V.verdikt_vergleich(16, 0, 40, 24, 60)
    assert (v.art, v.kategorie) == ("success", "CJLOSS besser") and "nur CJLOSS 16, nur LO 0, p = 0,000" in v.text


def test_vergleich_lo_besser():
    v = V.verdikt_vergleich(1, 40, 3, 42, 100)
    assert (v.art, v.kategorie) == ("warning", "LO besser") and "nur CJLOSS 1, nur LO 40" in v.text


def test_vergleich_kein_unterschied_bei_rauschen_und_bei_schwellenrand():
    v = V.verdikt_vergleich(2, 1, 12, 11, 40)
    assert v.kategorie == "kein Unterschied erkennbar" and v.art == "info"
    assert V.verdikt_vergleich(0, 4, 5, 9, 40).kategorie == "kein Unterschied erkennbar"        # p = 0,125
    assert V.verdikt_vergleich(0, 5, 5, 10, 40).kategorie == "kein Unterschied erkennbar"        # p = 0,0625: knapp nicht unter 0,05
    assert V.verdikt_vergleich(0, 6, 5, 11, 40).kategorie == "LO besser"                         # p = 0,03125
    assert V.verdikt_vergleich(6, 0, 11, 5, 40).kategorie == "CJLOSS besser"
    assert V.verdikt_vergleich(5, 5, 20, 20, 40).kategorie == "kein Unterschied erkennbar"       # gleich viele


def test_vergleich_gleichstand_ohne_abweichung_drei_faelle():
    assert V.verdikt_vergleich(0, 0, 60, 60, 60).kategorie == "beide lösen alle"
    assert V.verdikt_vergleich(0, 0, 0, 0, 60).kategorie == "beide scheitern"
    assert V.verdikt_vergleich(0, 0, 25, 25, 60).kategorie == "gleich"
    assert V.verdikt_vergleich(0, 0, 0, 0, 0).kategorie == "beide lösen alle"                     # leer (0 von 0): die erste Regel greift; die App rechnet nie mit 0 Instanzen


def test_vergleich_beide_loesen_alle_nur_wenn_die_zahl_stimmt():
    assert V.verdikt_vergleich(0, 0, 5, 5, 5).kategorie == "beide lösen alle"
    assert V.verdikt_vergleich(0, 0, 4, 4, 5).kategorie == "gleich"


# ----------------------------------------------------------------------------------------------- verdikt_gitter
def test_verdikt_gitter_v1_form():
    ds = [0.5, 0.8, 1.2]
    v = V.verdikt_gitter(ds, [20, 19, 2], [20, 5, 0], 16, 0, 20)
    assert v["lo"][0] == 1 and v["cjloss"][0] == 2 and v["vergleich"].kategorie == "CJLOSS besser"


def test_verdikt_gitter_leichter_bereich_beide_loesen_alle():
    v = V.verdikt_gitter([0.3, 0.4, 0.5], [20, 20, 20], [20, 20, 20], 0, 0, 20)
    assert v["lo"][0] is None and v["cjloss"][0] is None and v["vergleich"].kategorie == "beide lösen alle"


def test_verdikt_gitter_kein_effekt_unten_und_oben():
    v = V.verdikt_gitter([0.5, 1.5], [0, 0], [0, 0], 0, 0, 20)
    assert v["lo"][0] == 0 and v["cjloss"][0] == 0 and v["vergleich"].kategorie == "beide scheitern"


# ----------------------------------------------------------------------------------------------- verdikt_gegenfall
def test_gegenfall_alle_vier_kategorien_und_fehler():
    ds = [0.8, 1.25, 1.5, 1.6, 1.7]
    irg = [40, 39, 35, 22, 0]
    pl = [40, 12, 2, 10, 0]
    assert V.verdikt_gegenfall(ds, irg, pl, 40) == ["gleich", "Gegenfall sichtbar", "Gegenfall sichtbar", "Lücke im Rauschen", "nichts gefunden"]
    with pytest.raises(ValueError):
        V.verdikt_gegenfall([1.0], [3], [4], 10)


def test_gegenfall_rand_der_wilson_grenzen():
    # 24 von 40 „irgendeine“ ist knapp über 0,5 (Untergrenze unter 0,5): Rauschen, nicht sichtbar
    assert V.verdikt_gegenfall([1.2], [24], [5], 40) == ["Lücke im Rauschen"]
    assert V.verdikt_gegenfall([1.2], [35], [5], 40) == ["Gegenfall sichtbar"]


# ----------------------------------------------------------------------------------------------- verdikt_kk
def test_kk_besser_mit_und_ohne_gegenfall():
    v = V.verdikt_kk(300, 0, 0, 300)
    assert (v.art, v.kategorie) == ("success", "KK besser") and "Gegenfall" not in v.text and "KK besser in 300, gleich in 0, schlechter in 0 von 300" in v.text
    v = V.verdikt_kk(253, 38, 9, 300)
    assert v.kategorie == "KK besser" and "Gegenfall: KK ist in 9 Instanzen schlechter als Greedy." in v.text


def test_kk_greedy_besser_gleich_und_kein_unterschied():
    assert V.verdikt_kk(2, 0, 30, 32).kategorie == "Greedy besser"
    assert V.verdikt_kk(0, 50, 0, 50).kategorie == "gleich"
    assert V.verdikt_kk(5, 90, 4, 99).kategorie == "kein Unterschied erkennbar"
    assert V.verdikt_kk(5, 0, 0, 5).kategorie == "kein Unterschied erkennbar"            # p = 0,0625: nicht unter 0,05
    assert V.verdikt_kk(6, 0, 0, 6).kategorie == "KK besser"                              # p = 0,03125
    with pytest.raises(ValueError):
        V.verdikt_kk(1, 1, 1, 5)


# ----------------------------------------------------------------------------------------------- verdikt_halb
def test_halb_faelle():
    assert V.verdikt_halb(0, 120, 0, 0, 0, 0, 0).kategorie == "nicht anwendbar"
    assert V.verdikt_halb(55, 65, 0, 0, 0, 0, 0).kategorie == "nichts zu finden"
    assert V.verdikt_halb(55, 65, 30, 0, 0, 0, 0).kategorie == "beide finden nichts"
    v = V.verdikt_halb(55, 65, 30, 0, 26, 0, 26)
    assert (v.art, v.kategorie) == ("warning", "LO besser") and "LO findet 26, CJLOSS 0" in v.text and "die 65 Instanzen mit gerader Summe sind für CJLOSS nicht gemessen" in v.text
    assert V.verdikt_halb(100, 20, 90, 20, 3, 18, 1).kategorie == "CJLOSS besser"
    assert V.verdikt_halb(100, 20, 90, 2, 1, 1, 0).kategorie == "kein Unterschied erkennbar"


# ----------------------------------------------------------------------------------------------- verdikt_ueberlapp / kappa
def test_ueberlapp_vier_faelle():
    assert V.verdikt_ueberlapp((1.1, 1.07, 1.16), (0.97, 0.94, 1.0)) == "fällt"
    assert V.verdikt_ueberlapp((0.9, 0.85, 0.95), (1.1, 1.0, 1.2)) == "steigt"
    assert V.verdikt_ueberlapp((1.0, 0.9, 1.1), (0.95, 0.85, 1.05)) == "nicht unterscheidbar"
    assert V.verdikt_ueberlapp(None, (0.95, 0.85, 1.05)) == "kein d50 im Raster" == V.verdikt_ueberlapp((1, 1, 1), None)
    assert V.verdikt_ueberlapp((1.0, 0.9, 1.0), (0.9, 0.8, 0.9)) == "nicht unterscheidbar"     # Berührung gilt als Überlappung


def test_kappa_schritt_nur_wenn_alle_verfahren_uebereinstimmen():
    assert V.verdikt_kappa_schritt([(0.01, 0.05), (0.02, 0.06), (0.005, 0.04)]) == "steigt"
    assert V.verdikt_kappa_schritt([(-0.05, -0.01), (-0.06, -0.02), (-0.04, -0.005)]) == "fällt"
    assert V.verdikt_kappa_schritt([(0.01, 0.05), (-0.01, 0.06), (0.005, 0.04)]) == "nicht unterscheidbar"      # ein Verfahren schließt 0 ein
    assert V.verdikt_kappa_schritt([(0.01, 0.05), (-0.06, -0.02), (0.005, 0.04)]) == "nicht unterscheidbar"      # entgegengesetzte Seiten
    assert V.verdikt_kappa_schritt([]) == "nicht unterscheidbar"
    assert V.verdikt_kappa_schritt([(0.0, 0.05)]) == "nicht unterscheidbar"                                      # Rand 0 zählt nicht als Unterschied


def test_zahlenformat_mit_dezimalkomma():
    assert V._z(0.5, 2) == "0,50" and V._d(1.25) == "1,25" and V._z(0.0123, 3) == "0,012"
