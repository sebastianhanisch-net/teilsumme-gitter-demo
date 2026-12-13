"""Einheiten und Randfälle der Kernmodule (Instanz, exakt, LLL, Gitter, Partition), je Einheit an einer Mini-Instanz von Hand geprüft (DEMO-PLAYBOOK §1b, §12)."""

import itertools
import math

import pytest

import tsg_exakt as X
import tsg_gitter as G
import tsg_instanz as I
import tsg_lll as L
import tsg_partition as P

# ----------------------------------------------------------------------------------------------- Instanz


def test_bits_fuer_dichte_rundet_und_hat_untergrenze():
    assert I.bits_fuer_dichte(20, 0.5) == 40 and I.bits_fuer_dichte(30, 0.8) == 38 and I.bits_fuer_dichte(30, 0.7) == 43
    assert I.bits_fuer_dichte(3, 100) == 2  # nie unter 2 Bit
    with pytest.raises(ValueError):
        I.bits_fuer_dichte(10, 0)


def test_dichte_nach_definition_und_randfall_einer_zahl():
    assert I.dichte([1, 2, 4, 8]) == pytest.approx(4 / 3)
    assert I.dichte([1, 1, 1]) == math.inf        # max a = 1: log2 = 0
    assert I.dichte([255]) == pytest.approx(1 / math.log2(255))


def test_erzeuge_ist_deterministisch_und_haelt_die_grenzen():
    a = I.erzeuge(12, 9, 3, 100001)
    assert a == I.erzeuge(12, 9, 3, 100001) and a != I.erzeuge(12, 9, 4, 100001) and a != I.erzeuge(12, 9, 3, 100002)
    assert a.n == 12 and all(1 <= z < 2 ** 9 for z in a.a)
    assert a.s == sum(z for z, x in zip(a.a, a.x) if x) and any(a.x) and a.ziel == "gepflanzt"
    assert X.zaehle_loesungen(list(a.a), a.s) >= 1


def test_ziel_halb_ist_die_halbe_summe_ohne_gepflanzte_loesung():
    h = I.erzeuge(10, 8, 0, 100001, "halb")
    assert h.s == sum(h.a) // 2 and h.x is None and h.ziel == "halb"
    assert I.erzeuge(10, 8, 0, 100001, "halb").a != I.erzeuge(10, 8, 0, 100001, "gepflanzt").a   # getrennte Seeds je Ziel


def test_erzeuge_randfaelle_n_gleich_1_und_ungueltige_eingaben():
    e = I.erzeuge(1, 5, 0, 7)
    assert e.x == (1,) and e.s == e.a[0]                     # n = 1: die einzige Zahl muss gewählt sein
    for schlecht in ((0, 5), (3, 0)):
        with pytest.raises(ValueError):
            I.erzeuge(*schlecht, 0, 7)
    with pytest.raises(ValueError):
        I.erzeuge(3, 5, 0, 7, "anders")


def test_gepflanzte_auswahl_ist_im_mittel_halb_besetzt():
    anteil = sum(sum(I.erzeuge(40, 20, k, 100001).x) for k in range(60)) / (40 * 60)
    assert 0.45 < anteil < 0.55


# ----------------------------------------------------------------------------------------------- exakte Verfahren


def test_zaehlen_randfaelle_ziel_null_ziel_summe_und_unmoeglich():
    a = [3, 5, 9]
    assert X.zaehle_loesungen(a, 0) == X.zaehle_dp(a, 0) == X.zaehle_aufzaehlung(a, 0) == 1     # die leere Menge zählt
    assert X.zaehle_loesungen(a, 17) == X.zaehle_dp(a, 17) == X.zaehle_aufzaehlung(a, 17) == 1   # alle Zahlen
    assert X.zaehle_loesungen(a, 18) == X.zaehle_dp(a, 18) == X.zaehle_aufzaehlung(a, 18) == 0
    assert X.zaehle_loesungen(a, 1) == 0


def test_zaehlen_gleiche_zahlen_zaehlt_mehrfach():
    a = [4, 4, 4, 4]
    assert X.zaehle_loesungen(a, 8) == X.zaehle_dp(a, 8) == X.zaehle_aufzaehlung(a, 8) == math.comb(4, 2)


def test_zaehlen_ungerade_n_und_n_gleich_1():
    assert X.zaehle_loesungen([6], 6) == 1 and X.zaehle_loesungen([6], 5) == 0 and X.zaehle_loesungen([6], 0) == 1
    assert X.zaehle_loesungen([1, 2, 3, 4, 5], 7) == X.zaehle_aufzaehlung([1, 2, 3, 4, 5], 7) == 3


def test_zaehlen_mit_zahlen_ueber_int64_rechnet_mit_python_ganzzahlen():
    a = [2 ** 70 + k for k in range(1, 9)]
    s = a[0] + a[3] + a[5]
    assert sum(a) >= X.INT64_GRENZE
    erwartet = sum(1 for t in itertools.combinations(range(1, 9), 3) if sum(t) == 11)      # Dreiermengen der Zusatzwerte 1 … 8 mit Summe 11
    assert erwartet == 5
    assert X.zaehle_loesungen(a, s) == X.zaehle_aufzaehlung(a, s) == erwartet
    assert X.zaehle_loesungen(a, s + 1) == X.zaehle_aufzaehlung(a, s + 1) == sum(1 for t in itertools.combinations(range(1, 9), 3) if sum(t) == 12)
    assert X.zaehle_loesungen(a, s + 2 ** 69) == 0


def test_mitm_summen_und_dp_zellen_zaehler():
    assert X.mitm_summen(8) == 32 and X.mitm_summen(9) == 16 + 32 and X.mitm_summen(1) == 1 + 2
    assert X.dp_zellen(8, 524) == 4200


def test_exakt_diff_randfaelle():
    for f in (X.exakt_diff_mitm, X.exakt_diff_dp, X.exakt_diff_aufzaehlung):
        assert f([5]) == 5 and f([5, 5]) == 0 and f([5, 4]) == 1 and f([3, 3, 3]) == 3 and f([7, 7, 7, 7, 7, 7]) == 0
    assert X.exakt_diff_mitm([]) == 0
    with pytest.raises(ValueError):
        X.exakt_diff_mitm([2 ** 62])


# ----------------------------------------------------------------------------------------------- LLL


def test_lll_leere_und_einzeilige_basis():
    assert L.lll([]) == ([], 0, 0)
    b, t, k = L.lll([[3, 4]])
    assert b == [[3, 4]] and t == 0 and k == 0


def test_lll_ganzzahlig_mit_zaehler_an_der_hand_der_zweier_basis():
    basis = [[1, 0], [1, 1]]            # schon reduziert in dem Sinn, dass b2 − b1 = (0, 1) kürzer ist: eine Größenreduktion, keine Vertauschung nötig
    b, tausch, kuerz = L.lll(basis)
    assert sorted(map(tuple, b)) == [(0, 1), (1, 0)] and kuerz >= 1
    assert abs(round(math.sqrt(sum(x * x for x in b[0])), 9)) == 1


def test_lll_delta_grenzen():
    ok = [[1, 0], [0, 1]]
    L.lll(ok, 1, 1)           # δ = 1 ist erlaubt
    L.lll(ok, 26, 100)        # knapp über 1/4
    for dn, dd in ((1, 4), (25, 100), (101, 100), (0, 1)):
        with pytest.raises(ValueError):
            L.lll(ok, dn, dd)


def test_lll_abhaengige_zeilen_und_nullzeile_loesen_basis_abhaengig_aus():
    with pytest.raises(L.BasisAbhaengig):
        L.lll([[1, 2], [2, 4]])
    with pytest.raises(L.BasisAbhaengig):
        L.lll([[0, 0], [1, 1]])
    with pytest.raises(L.BasisAbhaengig):
        L.lll([[1, 1], [1, 1], [0, 1]])


def test_lll_aendert_die_eingabe_nicht():
    basis = [[5, 1, 0], [7, 0, 1], [11, 0, 0]]
    kopie = [list(z) for z in basis]
    L.lll(basis)
    assert basis == kopie


# ----------------------------------------------------------------------------------------------- Gitter


def test_gitter_aufbau_von_hand_n3():
    a, s = [3, 5, 9], 8
    N = G.skalierung(3)
    assert N == 1 + 2 == 3
    assert G.gitter(a, s, "LO") == [[1, 0, 0, 9], [0, 1, 0, 15], [0, 0, 1, 27], [0, 0, 0, 24]]
    assert G.gitter(a, s, "CJLOSS") == [[2, 0, 0, 18], [0, 2, 0, 30], [0, 0, 2, 54], [1, 1, 1, 48]]


def test_gitter_unbekannte_art_und_skalierung():
    with pytest.raises(ValueError):
        G.gitter([1], 1, "BKZ")
    assert [G.skalierung(n) for n in (1, 3, 4, 8, 9, 15, 16, 50)] == [3, 3, 4, 4, 5, 5, 6, 9]


def test_cjloss_bei_summe_gleich_2s_nicht_anwendbar_lo_schon():
    a, s = [2, 4, 6, 8], 10
    assert not G.anwendbar(a, s, "CJLOSS") and G.anwendbar(a, s, "LO")
    r = G.loese(a, s, "CJLOSS")
    assert (r.anwendbar, r.erfolg, r.loesung, r.vertauschungen, r.reduktionen) == (False, False, None, 0, 0)
    assert G.loese(a, s, "LO").anwendbar


def test_lese_loesung_beide_vorzeichen_und_keine_scheinloesungen():
    a, s = [3, 5, 9], 8
    assert G.lese_loesung(a, s, [[1, 1, 0, 0]], "LO") == [1, 1, 0]
    assert G.lese_loesung(a, s, [[-1, -1, 0, 0]], "LO") == [1, 1, 0]       # negatives Vorzeichen derselben Zeile
    assert G.lese_loesung(a, s, [[0, 0, 0, 0]], "LO") is None                # leere Auswahl ist keine Lösung
    assert G.lese_loesung(a, s, [[1, 1, 0, 3]], "LO") is None                # letzte Koordinate nicht 0
    assert G.lese_loesung(a, s, [[1, 0, 0, 0]], "LO") is None                # Summe stimmt nicht
    assert G.lese_loesung(a, s, [[1, 1, -1, 0]], "LO") is None               # kein 0/1-Vektor
    assert G.lese_loesung(a, s, [[1, 1, -1, 0]], "CJLOSS") == [1, 1, 0]      # ±1-Vektor: (1 + t) / 2
    assert G.lese_loesung(a, s, [[1, 1, 0, 0]], "CJLOSS") is None            # CJLOSS braucht lauter ±1


@pytest.mark.parametrize("art", G.ARTEN)
def test_gitter_randfaelle_ziel_gleich_summe_und_n_gleich_1(art):
    a = [3, 5, 9]
    r = G.loese(a, sum(a), art)
    assert r.anwendbar == G.anwendbar(a, sum(a), art)
    if r.erfolg:                      # ob die reduzierte Basis die Lösung zeigt, ist offen; wenn ja, muss sie stimmen
        assert sum(x * z for x, z in zip(r.loesung, a)) == sum(a)
    r1 = G.loese([7], 7, art)
    assert r1.anwendbar and r1.erfolg and r1.loesung == (1,)


def test_gitter_gleiche_zahlen_jede_gefundene_auswahl_hat_zwei_zahlen():
    a = [10, 10, 10, 10, 10]
    r = G.loese(a, 20, "LO")
    assert r.anwendbar
    if r.erfolg:                                # eine von 10 gleichwertigen Auswahlen
        assert sum(r.loesung) == 2


# ----------------------------------------------------------------------------------------------- Partition


def test_greedy_und_kk_randfaelle():
    assert P.greedy_diff([]) == 0 and P.kk_diff([]) == 0
    assert P.greedy_diff([9]) == 9 and P.kk_diff([9]) == 9
    assert P.greedy_diff([4, 4]) == 0 and P.kk_diff([4, 4]) == 0
    assert P.greedy_diff([1, 1, 1]) == 1 and P.kk_diff([1, 1, 1]) == 1
    assert P.greedy_diff([3, 3, 3, 3]) == 0 and P.kk_diff([3, 3, 3, 3]) == 0


def test_greedy_gleichstand_geht_in_menge_a():
    d, schritte = P.greedy_ablauf([5, 5])
    assert d == 0 and [s[1] for s in schritte] == ["A", "B"]


def test_gegenfall_kk_schlechter_als_greedy_existiert_an_einer_kleinen_instanz():
    """Gegenfall zu „KK ist besser“: eine Instanz, in der Greedy einen kleineren Unterschied lässt als KK (gefunden durch Suche, hier festgehalten)."""
    gefunden = None
    for k in range(400):
        a = list(I.erzeuge(10, 16, k, 100001, "halb").a)
        if P.kk_diff(a) > P.greedy_diff(a):
            gefunden = a
            break
    assert gefunden is not None
    assert P.kk_diff(gefunden) > P.greedy_diff(gefunden) >= X.exakt_diff_mitm(gefunden)


def test_perfekt_und_kappa():
    assert P.perfekt(0, [2, 2]) and not P.perfekt(2, [2, 2, 4]) and P.perfekt(1, [2, 3]) and not P.perfekt(0, [2, 3])
    assert P.kappa(40, 16) == 2.5
