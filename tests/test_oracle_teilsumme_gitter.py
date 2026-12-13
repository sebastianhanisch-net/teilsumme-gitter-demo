"""Orakel-Tests: jede Kerneinheit gegen einen ANDEREN Rechenweg, auf Mini-Instanzen mit festen Zufalls-Seeds (unter 10 s).

Orakel: Aufzählung aller 2^n Teilmengen (`orakel_hilfen.teilmengen_mit_summe`, `kleinster_unterschied`), Zählungs-DP, Brüche (Gram-Schmidt in `fractions`)
und die Definitionen (Reduziertheit, Determinanten, Unimodularität). Das Gitter wird nie als Wahrheit benutzt: seine Funde werden gegen die Aufzählung geprüft."""

from fractions import Fraction

import pytest

import orakel_hilfen as O
import tsg_exakt as X
import tsg_experimente as E
import tsg_gitter as G
import tsg_instanz as I
import tsg_lll as L
import tsg_partition as P

BEREICH = 100777


def _instanzen(n, b, anzahl, ziel="gepflanzt"):
    return [I.erzeuge(n, b, k, BEREICH, ziel) for k in range(anzahl)]


@pytest.mark.parametrize("n,b", [(6, 4), (9, 6), (12, 8), (14, 10)])
def test_loesungszahl_mitm_dp_und_aufzaehlung_stimmen_ueberein(n, b):
    for inst in _instanzen(n, b, 15):
        a = list(inst.a)
        for s in (inst.s, inst.s + 1, sum(a) // 2, 0, sum(a)):
            erwartet = len(O.teilmengen_mit_summe(a, s))
            assert X.zaehle_loesungen(a, s) == X.zaehle_dp(a, s) == X.zaehle_aufzaehlung(a, s) == erwartet, (a, s)


@pytest.mark.parametrize("n,b", [(5, 3), (8, 5), (13, 9)])
def test_exakter_unterschied_drei_wege_gegen_orakel(n, b):
    for inst in _instanzen(n, b, 20, "halb"):
        a = list(inst.a)
        orakel = O.kleinster_unterschied(a)
        assert X.exakt_diff_mitm(a) == X.exakt_diff_dp(a) == X.exakt_diff_aufzaehlung(a) == orakel, a


@pytest.mark.parametrize("n,b", [(6, 4), (10, 7), (14, 12)])
def test_kk_und_greedy_nie_besser_als_exakt_und_gleiche_paritaet(n, b):
    for inst in _instanzen(n, b, 25, "halb"):
        a = list(inst.a)
        e = O.kleinster_unterschied(a)
        g, k = P.greedy_diff(a), P.kk_diff(a)
        assert e <= g and e <= k
        assert g % 2 == k % 2 == e % 2 == sum(a) % 2
        assert P.perfekt(e, a) == (e <= 1)


def test_kk_ablauf_liefert_eine_echte_zweiteilung_mit_dem_unterschied_von_kk():
    for inst in _instanzen(12, 10, 40, "halb"):
        a = list(inst.a)
        d, folge, ka, kb = P.kk_ablauf(a)
        assert d == P.kk_diff(a) and ka | kb == set(range(len(a))) and not (ka & kb)
        assert abs(sum(a[i] for i in ka) - sum(a[i] for i in kb)) == d
        assert len(folge) == len(a) - 1


def test_greedy_ablauf_summen_nach_den_schritten():
    for inst in _instanzen(11, 9, 20, "halb"):
        a = list(inst.a)
        d, schritte = P.greedy_ablauf(a)
        a_sum = sum(x for x, seite, _, _ in schritte if seite == "A")
        assert d == abs(2 * a_sum - sum(a)) and schritte[-1][2] == a_sum


@pytest.mark.parametrize("art", G.ARTEN)
@pytest.mark.parametrize("dnum,dden", [(99, 100), (3, 4)])
def test_lll_ergebnis_ist_reduziert_hat_gleiche_determinante_und_gleiches_gitter(art, dnum, dden):
    delta = Fraction(dnum, dden)
    for inst in _instanzen(8, 7, 6):
        a, s = list(inst.a), inst.s
        if not G.anwendbar(a, s, art):
            continue
        b0 = G.gitter(a, s, art)
        b1, tausch, kuerz = L.lll(b0, dnum, dden)
        gross, lovasz = O.ist_reduziert(b1, delta)
        assert gross and lovasz
        assert O.gram_det(b1) == O.gram_det(b0) == G.determinante_erwartet(a, s, art) ** 2
        gleich, det = O.umrechnung_ganz_det1(b0, b1)
        assert gleich and abs(det) == 1
        bruch, t2, k2 = O.lll_bruch(b0, delta)
        assert (bruch, t2, k2) == (b1, tausch, kuerz)


@pytest.mark.parametrize("art", G.ARTEN)
def test_jeder_gitterfund_ist_eine_echte_loesung_und_laut_aufzaehlung_moeglich(art):
    """Gegen die Definition: summiert die gelesene Auswahl zum Ziel, und gibt es nach der Aufzählung überhaupt Lösungen?"""
    funde = 0
    for inst in _instanzen(10, 8, 40):
        a, s = list(inst.a), inst.s
        r = G.loese(a, s, art)
        if not r.anwendbar:
            continue
        if r.erfolg:
            funde += 1
            assert sum(x * z for x, z in zip(r.loesung, a)) == s and any(r.loesung) and set(r.loesung) <= {0, 1}
            assert len(O.teilmengen_mit_summe(a, s)) >= 1
    assert funde > 0                                                          # bei d = 1,25 (n = 10, b = 8) findet das Gitter manche Lösung


def test_halbe_summe_loesungen_nur_wenn_es_laut_aufzaehlung_eine_gibt():
    for inst in _instanzen(10, 6, 60, "halb"):
        a, s = list(inst.a), inst.s
        existiert = len(O.teilmengen_mit_summe(a, s)) >= 1
        assert existiert == (X.zaehle_loesungen(a, s) >= 1)
        for art in G.ARTEN:
            r = G.loese(a, s, art)
            assert not (r.erfolg and not existiert)


def test_gitter_zelle_zaehler_stimmen_mit_einer_neurechnung_je_instanz_ueberein():
    n, d, m = 10, 0.8, 14
    z = E.gitter_zelle(n, d, m, BEREICH, zaehle=True)
    b = I.bits_fuer_dichte(n, d)
    pl = {"LO": 0, "CJLOSS": 0}
    irg = {"LO": 0, "CJLOSS": 0}
    nur_c = nur_l = eind = fertig = uebersprungen = 0
    nummer = -1
    while fertig < m:
        nummer += 1
        inst = I.erzeuge(n, b, nummer, BEREICH, "gepflanzt")
        if 2 * inst.s == sum(inst.a):
            uebersprungen += 1
            continue
        fertig += 1
        eind += len(O.teilmengen_mit_summe(list(inst.a), inst.s)) == 1
        gef = {}
        for art in G.ARTEN:
            r = G.loese(list(inst.a), inst.s, art)
            irg[art] += r.erfolg
            gef[art] = r.erfolg and r.loesung == inst.x
            pl[art] += gef[art]
        nur_c += gef["CJLOSS"] and not gef["LO"]
        nur_l += gef["LO"] and not gef["CJLOSS"]
    assert (z["LO"]["pl"], z["CJLOSS"]["pl"], z["LO"]["irg"], z["CJLOSS"]["irg"]) == (pl["LO"], pl["CJLOSS"], irg["LO"], irg["CJLOSS"])
    assert (z["nur_C"], z["nur_L"], z["eindeutig"], z["uebersprungen"], z["b"]) == (nur_c, nur_l, eind, uebersprungen, b)
    for art in G.ARTEN:
        assert z[art]["pl"] <= z[art]["irg"] <= m


def test_kk_zelle_gegen_einzelrechnung():
    z = E.kk_zelle(9, 6, 30, BEREICH, exakt=True)
    kk = gr = ex = 0
    besser = schlechter = gleich = 0
    for k in range(30):
        a = list(I.erzeuge(9, 6, k, BEREICH, "halb").a)
        g, d, e = P.greedy_diff(a), P.kk_diff(a), O.kleinster_unterschied(a)
        besser += d < g
        schlechter += d > g
        gleich += d == g
        kk += d == e
        gr += P.perfekt(e, a)
    assert (z["besser"], z["gleich"], z["schlechter"], z["kk_gleich_exakt"], z["perfekt_exakt"]) == (besser, gleich, schlechter, kk, gr)
    assert z["besser"] + z["gleich"] + z["schlechter"] == z["m"] == 30


def test_perfekt_zelle_gegen_aufzaehlung_und_gegen_exakte_anteile_n5():
    z = E.perfekt_zelle(8, 5, 25, BEREICH)
    erwartet = sum(O.kleinster_unterschied(list(I.erzeuge(8, 5, k, BEREICH, "halb").a)) <= 1 for k in range(25))
    assert z["perfekt"] == erwartet and z["kappa"] == 5 / 8


def test_halb_zelle_gegen_einzelrechnung():
    z = E.halb_zelle(10, 1.25, 30, BEREICH)
    b = I.bits_fuer_dichte(10, 1.25)
    ung = ger = ex_ung = lo_ung = cj_ung = 0
    for k in range(30):
        inst = I.erzeuge(10, b, k, BEREICH, "halb")
        a = list(inst.a)
        existiert = len(O.teilmengen_mit_summe(a, inst.s)) >= 1
        lo = G.loese(a, inst.s, "LO").erfolg
        if sum(a) % 2 == 0:
            ger += 1
            continue
        ung += 1
        ex_ung += existiert
        lo_ung += lo
        cj_ung += G.loese(a, inst.s, "CJLOSS").erfolg
    assert (z["ung"], z["ger"], z["ex_ung"], z["lo_ung"], z["cj_ung"]) == (ung, ger, ex_ung, lo_ung, cj_ung)
