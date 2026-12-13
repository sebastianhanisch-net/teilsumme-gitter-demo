"""Schätzer (d50, κ50), Bootstrap und Rechenbudget von Experiment 1, an von Hand gerechneten Kurven. Kein Zeit-Assert: die Zeiten sind Eingabe, nie Messung."""

import math

import pytest

import tsg_experimente as E
from tsg_rng import SplitMix64


# ----------------------------------------------------------------------------------------------- Schnitte
def test_schnitt_von_links_interpoliert_linear():
    assert E.schnitt_von_links([0.5, 0.8, 1.2], [1.0, 0.75, 0.25]) == pytest.approx(0.8 + 0.5 * 0.4)    # Quote 0,5 liegt genau in der Mitte zwischen 0,8 und 1,2
    assert E.schnitt_von_links([0.5, 0.8], [1.0, 0.0]) == pytest.approx(0.65)


def test_schnitt_von_links_randfaelle():
    assert E.schnitt_von_links([0.5, 0.8], [0.4, 0.1]) == 0.5          # schon der erste Punkt unter 0,5
    assert E.schnitt_von_links([0.5, 0.8], [1.0, 0.9]) is None         # nie unterschritten
    assert E.schnitt_von_links([0.5, 0.8], [0.5, 0.2]) == pytest.approx(0.5 + (0.5 - 0.5) / (0.5 - 0.2) * 0.3)   # genau 0,5 zählt nicht als darunter: Schnitt im Intervall
    assert E.schnitt_von_links([1.0], [0.9]) is None
    assert E.schnitt_von_links([1.0], [0.1]) == 1.0


def test_schnitt_von_links_nimmt_die_erste_unterschreitung_nicht_die_letzte():
    xs, q = [0.3, 0.6, 0.9, 1.2, 1.5], [1.0, 0.2, 0.2, 0.9, 0.9]
    assert E.schnitt_von_links(xs, q) == pytest.approx(0.3 + (0.5 / 0.8) * 0.3)


def test_schnitt_von_oben_ignoriert_einen_ersten_punkt_unter_der_grenze():
    assert E.schnitt_von_oben([0.5, 1.0], [0.4, 0.1]) is None
    assert E.schnitt_von_oben([0.5, 1.0, 1.5], [0.9, 0.7, 0.3]) == pytest.approx(1.0 + 0.5 * 0.5)


def test_quantil_wie_numpy_linear():
    np = pytest.importorskip("numpy")
    for liste in ([1.0], [1.0, 2.0], [3.0, 1.0, 9.0, 4.0, 7.0]):
        s = sorted(liste)
        for q in (0.0, 0.1, 0.5, 0.9, 1.0):
            assert E.quantil(s, q) == pytest.approx(float(np.percentile(s, 100 * q)))


# ----------------------------------------------------------------------------------------------- Bootstrap
def test_binomial_ziehen_randfaelle_und_mittel():
    r = SplitMix64(5)
    assert E.binomial_ziehen(r, 50, 0.0) == 0 and E.binomial_ziehen(r, 50, 1.0) == 50 and E.binomial_ziehen(r, 0, 0.5) == 0
    r = SplitMix64(6)
    mittel = sum(E.binomial_ziehen(r, 100, 0.3) for _ in range(300)) / 300
    assert 28 < mittel < 32


def test_bootstrap_ist_deterministisch_und_haelt_median_zwischen_den_quantilen():
    xs, erf, ms = [0.5, 0.8, 1.2], [20, 12, 2], [20, 20, 20]
    a = E.bootstrap_schnitt(xs, erf, ms, 200, 123)
    assert a == E.bootstrap_schnitt(xs, erf, ms, 200, 123) and a != E.bootstrap_schnitt(xs, erf, ms, 200, 124)
    med, lo, hi, nie = a
    assert lo <= med <= hi and nie == 0 and xs[0] <= lo and hi <= xs[-1]


def test_bootstrap_ohne_streuung_bei_lauter_0_und_1():
    med, lo, hi, nie = E.bootstrap_schnitt([0.5, 0.8], [20, 0], [20, 20], 50, 1)
    assert med == lo == hi == pytest.approx(0.65) and nie == 0


def test_bootstrap_kein_schnitt():
    assert E.bootstrap_schnitt([0.5, 0.8], [20, 20], [20, 20], 30, 1) == (None, None, None, 30)
    assert E.d50_mit_bootstrap([0.5, 0.8], [20, 20], [20, 20], 1) is None


def test_d50_mit_bootstrap_schaetzwert_gleich_schnitt_der_anteile():
    est, med, lo, hi, nie = E.d50_mit_bootstrap([0.5, 0.8, 1.2], [20, 12, 2], [20, 20, 20], 9)
    assert est == pytest.approx(E.schnitt_von_links([0.5, 0.8, 1.2], [1.0, 0.6, 0.1]))
    assert lo <= med <= hi


# ----------------------------------------------------------------------------------------------- κ50, drei Schätzer
KAPPA_XS = [0.5, 0.75, 1.0, 1.25, 1.5]


def test_k50_logit_und_fit_treffen_eine_symmetrische_logistische_kurve():
    # P(κ) = 1 / (1 + exp(5 (κ − 1)))  →  κ50 = 1
    anteile = [1 / (1 + math.exp(5 * (x - 1))) for x in KAPPA_XS]
    m = 100000
    erf = [round(a * m) for a in anteile]
    assert E.k50_logit(KAPPA_XS, [k / m for k in erf]) == pytest.approx(1.0, abs=0.01)
    assert E.k50_fit(KAPPA_XS, erf, m) == pytest.approx(1.0, abs=0.01)
    assert E.schnitt_von_oben(KAPPA_XS, [k / m for k in erf]) == pytest.approx(1.0, abs=0.02)


def test_k50_fit_ohne_genug_punkte_und_bei_steigender_kurve():
    assert E.k50_fit(KAPPA_XS, [100, 100, 100, 0, 0], 100) is None           # keine Punkte im offenen Bereich (0,02; 0,98)
    assert E.k50_fit(KAPPA_XS, [10, 30, 50, 70, 90], 100) is None            # steigend: kein Abfall, kein κ50


def test_kappa_schritte_trennt_klaren_anstieg_von_gleichstand():
    def kurve(k50, m=300):
        return ([x / 20 for x in range(10, 31)], [round(m / (1 + math.exp(30 * (x / 20 - k50)))) for x in range(10, 31)], m)

    gleich = E.kappa_schritte({12: kurve(1.0), 16: kurve(1.0)}, 100, 7)
    assert gleich["schritte"][0]["kategorie"] == "nicht unterscheidbar"
    steigt = E.kappa_schritte({12: kurve(0.9), 16: kurve(1.15)}, 100, 7)
    assert steigt["schritte"][0]["kategorie"] == "steigt"
    assert set(steigt["schaetzung"][12]) == {"L", "G", "F"} and steigt["schaetzung"][16]["L"] > steigt["schaetzung"][12]["L"]
    fallend = E.kappa_schritte({12: kurve(1.15), 16: kurve(0.9)}, 100, 7)
    assert fallend["schritte"][0]["kategorie"] == "fällt"


# ----------------------------------------------------------------------------------------------- Rechenbudget
ZEITEN = {(20, "LO"): [(0.3, 0.01), (1.5, 0.04)], (20, "CJLOSS"): [(0.3, 0.01), (1.5, 0.04)],
          (40, "LO"): [(0.3, 0.1), (1.5, 0.4)], (40, "CJLOSS"): [(0.3, 0.1), (1.5, 0.4)]}


def test_schaetze_sekunden_von_hand_ein_punkt():
    # n = 20, d = 0,3: beide Gitter je 0,01 s, 10 Instanzen: 10 · 0,02 = 0,2 s
    assert E.schaetze_sekunden(ZEITEN, 20, [0.3], 10) == pytest.approx(0.2)
    assert E.schaetze_sekunden(ZEITEN, 20, [0.3, 0.3], 10) == pytest.approx(0.4)          # zwei Dichten: doppelt
    assert E.schaetze_sekunden(ZEITEN, 20, [0.3], 20) == pytest.approx(0.4)               # doppelte Instanzzahl: doppelt


def test_schaetze_sekunden_log_log_zwischen_den_dichten_und_linear_in_n():
    # Mitte der logarithmischen Dichtenachse zwischen 0,3 und 1,5, Zeit geometrisch zwischen 0,01 und 0,04 = 0,02 je Gitter
    d_mitte = math.sqrt(0.3 * 1.5)
    assert E.schaetze_sekunden(ZEITEN, 20, [d_mitte], 1) == pytest.approx(0.04)
    # n = 30 liegt in der Mitte zwischen 20 und 40: Mittel der beiden Reihen
    assert E.schaetze_sekunden(ZEITEN, 30, [0.3], 1) == pytest.approx(0.5 * 0.02 + 0.5 * 0.2)
    # außerhalb: nächste Reihe
    assert E.schaetze_sekunden(ZEITEN, 10, [0.3], 1) == pytest.approx(0.02) and E.schaetze_sekunden(ZEITEN, 99, [0.3], 1) == pytest.approx(0.2)
    # außerhalb der gemessenen Dichten: Randwert
    assert E.schaetze_sekunden(ZEITEN, 20, [0.1], 1) == pytest.approx(0.02) and E.schaetze_sekunden(ZEITEN, 20, [9.0], 1) == pytest.approx(0.08)


def test_plane_gitterlauf_aendert_nichts_unter_dem_budget():
    d, m, est, geaendert = E.plane_gitterlauf(ZEITEN, 20, [0.3, 0.5, 1.2], 20)
    assert (d, m, geaendert) == ([0.3, 0.5, 1.2], 20, False) and est <= 6.0


def test_plane_gitterlauf_senkt_zuerst_die_instanzzahl_bis_zur_untergrenze():
    zeiten = {(40, "LO"): [(0.3, 0.1)], (40, "CJLOSS"): [(0.3, 0.1)]}
    d, m, est, geaendert = E.plane_gitterlauf(zeiten, 30, [0.3, 0.4], 40, grenze_s=5.0)          # 40 · 2 · 0,2 = 16 s vor der Kürzung
    assert geaendert and d == [0.3, 0.4] and 8 <= m < 40 and est <= 5.0


def test_plane_gitterlauf_n40_hoechstens_zwei_punkte_und_nie_unter_zwei_punkte_und_acht_instanzen():
    zeiten = {(40, "LO"): [(0.3, 5.0)], (40, "CJLOSS"): [(0.3, 5.0)]}
    d, m, est, geaendert = E.plane_gitterlauf(zeiten, 40, [0.3, 0.5, 0.8, 1.2], 20)
    assert geaendert and len(d) == 2 and d == [0.3, 0.5] and m == 8                              # 8 · 2 · 10 s ist noch zu teuer: kleinste zulässige Auswahl
    d, m, est, geaendert = E.plane_gitterlauf(zeiten, 39, [0.3, 0.5, 0.8], 20)
    assert len(d) == 2 and m == 8                                                                 # unter n = 40 zählt nur das Budget, nie unter zwei Punkte


def test_plane_gitterlauf_schaetzung_gehoert_zur_ausgabe():
    d, m, est, _ = E.plane_gitterlauf(ZEITEN, 40, [0.3, 0.5, 0.8, 1.2], 20)
    assert est == pytest.approx(E.schaetze_sekunden(ZEITEN, 40, d, m))
