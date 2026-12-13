"""Handbeispiele des Plans (Teilsumme, Gitter, Partition), von Hand und mit zweiten Verfahren nachgerechnet; jede Zahl ein assert.

Die Instanz ist aus 400 erfundenen Instanzen (n = 8, b = 8) ausgesucht: „eindeutig, LO scheitert, CJLOSS gelingt“ traf in 16, davon 7 bei jeder Bauart der LLL
gleich. „LO scheitert“ gilt für diese Fassungen der LLL, nicht für die Instanz (bei |μ| = 1/2 ist die reduzierte Basis nicht eindeutig)."""

import math
from fractions import Fraction

import pytest

import orakel_hilfen as O
import tsg_exakt as X
import tsg_gitter as G
import tsg_lll as L
import tsg_partition as P

A = [31, 26, 72, 111, 17, 51, 127, 226]
S = 524
N = len(A)
LOESUNG = [1, 0, 1, 0, 1, 1, 1, 1]


def test_teilsumme_instanz_genau_eine_loesung_und_dichte():
    loesungen = O.teilmengen_mit_summe(A, S)
    assert len(loesungen) == 1
    assert [(loesungen[0] >> i) & 1 for i in range(N)] == LOESUNG
    assert sum(a * x for a, x in zip(A, LOESUNG)) == S == 31 + 72 + 17 + 51 + 127 + 226
    assert sum(A) == 661 and max(A).bit_length() == 8
    assert abs(N / math.log2(max(A)) - 8 / math.log2(226)) < 1e-12 and abs(N / math.log2(226) - 1.0230) < 0.0005
    assert len({sum(z for i, z in enumerate(A) if m >> i & 1) for m in range(1 << N)}) == 228


def test_mitm_dp_und_aufzaehlung_zaehlen_gleich():
    assert X.zaehle_loesungen(A, S) == X.zaehle_dp(A, S) == X.zaehle_aufzaehlung(A, S) == 1
    assert X.dp_zellen(N, S) == 8 * 525 == 4200
    assert X.mitm_summen(N) == 32  # 2 · 2^4
    reach = X.dp_erreichbar(A, S)
    assert reach >> S & 1 and reach >> (S + 0) & 1


@pytest.mark.parametrize("art", G.ARTEN)
def test_gitter_ist_n_plus_1_quadratisch_und_enthaelt_den_zielvektor(art):
    b0 = G.gitter(A, S, art)
    assert len(b0) == N + 1 and all(len(v) == N + 1 for v in b0)
    z = [sum(LOESUNG[i] * b0[i][j] for i in range(N)) - b0[N][j] for j in range(N + 1)]
    assert z[N] == 0
    assert z[:N] == (LOESUNG if art == "LO" else [2 * x - 1 for x in LOESUNG])


@pytest.mark.parametrize("art", G.ARTEN)
@pytest.mark.parametrize("dnum,dden", [(99, 100), (3, 4)])
def test_lll_zwei_unabhaengige_fassungen_stimmen_ueberein(art, dnum, dden):
    b0 = G.gitter(A, S, art)
    ganz, sg, dg = L.lll(b0, dnum, dden)
    bruch, sb, db = O.lll_bruch(b0, Fraction(dnum, dden))
    assert ganz == bruch and (sg, dg) == (sb, db)
    gross, lovasz = O.ist_reduziert(ganz, Fraction(dnum, dden))
    assert gross and lovasz
    assert O.gram_det(ganz) == O.gram_det(b0)
    erw = G.determinante_erwartet(A, S, art)
    assert O.gram_det(b0) == erw ** 2
    assert erw == (G.skalierung(N) * S if art == "LO" else 2 ** N * G.skalierung(N) * abs(2 * S - sum(A)))
    gleich, det = O.umrechnung_ganz_det1(b0, ganz)
    assert gleich and abs(det) == 1


def test_ergebnis_lo_scheitert_cjloss_gelingt_mit_zaehlern():
    erwartet = {("LO", 99, 100): (False, 45, 82), ("CJLOSS", 99, 100): (True, 51, 86), ("LO", 3, 4): (False, 28, 63), ("CJLOSS", 3, 4): (True, 34, 69)}
    for (art, dnum, dden), (erfolg, tausch, kuerz) in erwartet.items():
        r = G.loese(A, S, art, dnum, dden)
        assert (r.erfolg, r.vertauschungen, r.reduktionen) == (erfolg, tausch, kuerz), (art, dnum, dden)
        if erfolg:
            assert list(r.loesung) == LOESUNG


@pytest.mark.parametrize("art", G.ARTEN)
@pytest.mark.parametrize("dnum,dden", [(99, 100), (3, 4)])
def test_ergebnis_haengt_nicht_an_der_gleichstandsregel_dieses_beispiels(art, dnum, dden):
    """Dieses Beispiel bleibt bei zwei Lehrbuch-Fassungen (Rundung oben / gerade) gleich; das erste Beispiel des früheren Entwurfs tat das nicht."""
    for rundung in ("oben", "gerade"):
        rr = O.lll_lehrbuch(G.gitter(A, S, art), Fraction(dnum, dden), rundung)
        gross, lovasz = O.ist_reduziert(rr, Fraction(dnum, dden))
        assert gross and lovasz
        assert O.gram_det(rr) == O.gram_det(G.gitter(A, S, art))
        gefunden = G.lese_loesung(A, S, rr, art)
        assert (gefunden is not None) == (art == "CJLOSS"), (art, rundung)


def test_partition_handbeispiel_greedy_kk_exakt():
    p = [31, 24, 20, 16, 14, 10, 8, 7, 4]
    assert sum(p) == 134
    dg, schritte = P.greedy_ablauf(p)
    dk, folge, ka, kb = P.kk_ablauf(p)
    de = O.kleinster_unterschied(p)
    assert (dg, dk, de) == (4, 2, 0)
    assert [(x, seite) for x, seite, _, _ in schritte] == [(31, "A"), (24, "B"), (20, "B"), (16, "A"), (14, "B"), (10, "A"), (8, "A"), (7, "B"), (4, "A")]
    assert schritte[-1][2:] == (69, 65)  # A: 31 + 16 + 10 + 8 + 4, B: 24 + 20 + 14 + 7
    assert folge == [(31, 24, 7), (20, 16, 4), (14, 10, 4), (8, 7, 1), (7, 4, 3), (4, 4, 0), (3, 1, 2), (2, 0, 2)]
    assert ka | kb == set(range(len(p))) and not (ka & kb)
    assert abs(sum(p[i] for i in ka) - sum(p[i] for i in kb)) == dk
    assert dg % 2 == dk % 2 == de % 2 == sum(p) % 2
    assert X.exakt_diff_mitm(p) == X.exakt_diff_dp(p) == X.exakt_diff_aufzaehlung(p) == de
    assert P.greedy_diff(p) == dg and P.kk_diff(p) == dk


def test_lehrbuch_partition_8_7_6_5_4():
    l5 = [8, 7, 6, 5, 4]
    assert (P.greedy_diff(l5), P.kk_diff(l5), O.kleinster_unterschied(l5)) == (4, 2, 0)
    assert [f[2] for f in P.kk_ablauf(l5)[1]] == [1, 1, 3, 2]


def test_entartung_cjloss_bei_gerader_summe_hat_determinante_null():
    p = [31, 24, 20, 16, 14, 10, 8, 7, 4]
    s = sum(p) // 2
    assert sum(p) % 2 == 0 and not G.anwendbar(p, s, "CJLOSS") and G.anwendbar(p, s, "LO")
    assert O.det_bruch(G.gitter(p, s, "CJLOSS")) == 0
    assert abs(O.det_bruch(G.gitter(p, s, "LO"))) == (math.isqrt(len(p)) + 2) * s
    with pytest.raises(L.BasisAbhaengig):
        L.lll(G.gitter(p, s, "CJLOSS"))
    r = G.loese(p, s, "CJLOSS")
    assert not r.anwendbar and not r.erfolg and r.vertauschungen == 0
    ungerade = p[:-1] + [p[-1] + 1]
    assert sum(ungerade) % 2 == 1
    assert abs(O.det_bruch(G.gitter(ungerade, sum(ungerade) // 2, "CJLOSS"))) == 2 ** len(p) * (math.isqrt(len(p)) + 2)


def test_anteil_perfekter_aufteilungen_n5_exakt_ohne_zufall():
    """n = 5, b = 2, 3, 4 (κ = 0,4 / 0,6 / 0,8): alle (2^b − 1)^5 Folgen, zweimal gezählt (Bitset-Erreichbarkeit; für b = 2, 3 auch per Vorzeichenaufzählung)."""
    soll = {2: (236, 243), 3: (14431, 16807), 4: (467841, 759375)}
    anteile = {}
    for b, (ok, gesamt) in soll.items():
        anteil, k, g = O.anteil_perfekt(5, b)
        assert (k, g) == (ok, gesamt) and g == ((1 << b) - 1) ** 5
        anteile[b] = anteil
    assert anteile[2] >= anteile[3] >= anteile[4]
    for b in (2, 3):
        assert O.anteil_perfekt_vorzeichen(5, b) == soll[b][0]
