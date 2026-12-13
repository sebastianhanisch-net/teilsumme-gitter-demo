"""Randfälle der Auswertung: kleinste und größte Einstellungen, Reglergrenzen, ungültige Auswahl, Gleichstände (DEMO-PLAYBOOK §12). Kein Zeit-Assert."""

import pytest

import tsg_constants as C
import tsg_evaluation as ev
import tsg_instanz as I
import tsg_partition as P


def test_kleinste_gitter_einstellung_rechnet_und_summiert_stimmig():
    s = ev.Settings(n1=C.N1_MIN, dichten=(0.3, 0.4), m1=C.M1_MIN, delta=0.75, seed=9001)
    a = ev.analysiere_gitter(s)
    assert a.m == C.M1_MIN and len(a.zellen) == 2 and not a.geaendert
    for z in a.zellen:
        for art in ("LO", "CJLOSS"):
            assert 0 <= z[art]["pl"] <= z[art]["irg"] <= a.m


def test_groesste_gitter_einstellung_wird_vom_rechenbudget_gekuerzt():
    s = ev.Settings(n1=C.N1_MAX, dichten=(0.3, 0.5, 0.8, 1.2), m1=C.M1_MAX, seed=9001)
    plan = ev.E.plane_gitterlauf(ev.T.zeiten_fuer_schaetzer(), s.n1, s.dichten, s.m1, C.GRENZE_GITTER_S, C.M1_MIN_GEPLANT)
    assert plan[3] and len(plan[0]) <= 2 and plan[1] >= C.M1_MIN_GEPLANT
    assert plan[2] <= C.GRENZE_GITTER_S or (len(plan[0]) == 2 and plan[1] == C.M1_MIN_GEPLANT)


def test_zu_wenige_dichten_sind_ein_fehler_der_auswertung():
    with pytest.raises(ValueError):
        ev.analysiere_gitter(ev.Settings(dichten=(0.5,)))
    with pytest.raises(ValueError):
        ev.analysiere_gitter(ev.Settings(dichten=(0.3, 0.4, 0.5, 0.6, 0.7)))


def test_gitter_analyse_ist_deterministisch_im_zufalls_seed_und_aendert_sich_mit_ihm():
    s = ev.Settings(n1=12, dichten=(0.5, 1.25), m1=10, seed=9001)
    a, b = ev.analysiere_gitter(s), ev.analysiere_gitter(s)
    assert a.zellen == b.zellen and a.verdikt == b.verdikt
    c = ev.analysiere_gitter(ev.Settings(n1=12, dichten=(0.5, 1.25), m1=10, seed=9002))
    assert [z["CJLOSS"]["tausch"] for z in a.zellen] != [z["CJLOSS"]["tausch"] for z in c.zellen]


@pytest.mark.parametrize("n4,b4,m4", [(C.N4_MIN, C.B4_MIN, C.M4_MIN), (C.N4_EXAKT_BIS, 20, 50), (C.N4_EXAKT_BIS + 1, 20, 50), (C.N4_MAX, C.B4_MAX, 50)])
def test_kk_analyse_an_den_grenzen(n4, b4, m4):
    a = ev.analysiere_kk(ev.Settings(n4=n4, b4=b4, m4=m4))
    z = a.zelle
    assert z["besser"] + z["gleich"] + z["schlechter"] == m4 and a.exakt == (n4 <= C.N4_EXAKT_BIS)
    assert ("perfekt_exakt" in z) == a.exakt
    assert a.verdikt.art in ("success", "info", "warning")


def test_kk_bei_n_gleich_2_ist_gleich_greedy():
    """n = 2: beide Verfahren liefern die Differenz der beiden Zahlen (außerhalb der Reglergrenzen, nur Auswertung)."""
    import tsg_experimente as E

    z = E.kk_zelle(2, 8, 30, 100001)
    assert z["gleich"] == 30 and z["besser"] == z["schlechter"] == 0
    assert all(P.kk_diff(list(I.erzeuge(2, 8, k, 100001, "halb").a)) == P.greedy_diff(list(I.erzeuge(2, 8, k, 100001, "halb").a)) for k in range(30))


@pytest.mark.parametrize("n5,d5,m5", [(C.N5_MIN, 0.5, C.M5_MIN), (C.N5_MAX, 1.5, C.M5_MAX), (C.N5_MAX, 0.5, C.M5_MIN)])
def test_halb_analyse_an_den_grenzen(n5, d5, m5):
    a = ev.analysiere_halb(ev.Settings(n5=n5, d5=d5, m5=m5))
    z = a.zelle
    assert z["ung"] + z["ger"] == m5 and 0 <= z["cj_ung"] <= z["ex_ung"] <= z["ung"] and 0 <= z["lo_ung"] <= z["ex_ung"]
    assert a.verdikt.kategorie in {"nicht anwendbar", "nichts zu finden", "beide finden nichts", "LO besser", "CJLOSS besser", "kein Unterschied erkennbar"}


def test_halb_nur_ungerade_summe_zaehlt_fuer_cjloss():
    a = ev.analysiere_halb(ev.Settings(n5=12, d5=1.0, m5=40, seed=9001))
    z = a.zelle
    erwartet_ung = sum(sum(I.erzeuge(12, I.bits_fuer_dichte(12, 1.0), k, 9001, "halb").a) % 2 for k in range(40))
    assert z["ung"] == erwartet_ung


def test_settings_aus_preset_mit_anderem_zufalls_seed():
    name = next(iter(C.PRESETS))
    assert ev.settings_aus_preset(name, 100005).seed == 100005 and ev.settings_aus_preset(name).seed == C.DEFAULT_SEED
    assert ev.settings_aus_preset(name).dichten == tuple(sorted(C.PRESETS[name]["dichten"]))
