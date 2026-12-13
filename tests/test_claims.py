"""Jede Zahl der README steht hier: aus den eingefrorenen Tabellen (daten/*.json, `tools/tsg_make_tables.py`) neu gerechnet und im README-Text gesucht.

Die Zahlen des Plans in „Befunde und Korrekturen gegenüber dem Plan“ sind Zitate und hier nicht prüfbar; geprüft sind dort die neu gemessenen Werte.
Die Tabellen sind Messergebnisse mit festen Zufalls-Seed-Bereichen: die Tests rechnen nichts neu, sondern lesen sie über dieselben Funktionen wie die Seite."""

from pathlib import Path

import pytest

import tsg_constants as C
import tsg_tabellen as T
import tsg_texte as TX
import tsg_verdikt as V

README = (Path(__file__).resolve().parent.parent / "README.md").read_text(encoding="utf-8")


def z(x, stellen=0):
    return TX.zahl(x, stellen)


def da(text):
    assert text in README, text


def zelle(n, b):
    return next(c for c in T.gitter()["zellen"] if c["n"] == n and c["b"] == b)


def test_kernbotschaft_zahlen():
    cj20, cj50, lo20, lo50 = T.d50(20, "CJLOSS"), T.d50(50, "CJLOSS"), T.d50(20, "LO"), T.d50(50, "LO")
    da(f"von d = {z(cj20[1], 2)} bei n = 20 auf {z(cj50[1], 2)} bei n = 50, beim einfacheren (LO) von {z(lo20[1], 2)} auf {z(lo50[1], 2)}")
    ms = [c["m"] for c in T.gitter()["zellen"] if c["n"] in (20, 30, 40, 50)]
    da(f"{min(ms)} bis {max(ms)} je Zelle")
    da(f"Die Schwellen {z(C.SCHWELLE_LO, 4)} und {z(C.SCHWELLE_CJLOSS, 4)}")
    h = T.halb()["zellen"]
    da(f"{sum(c['cj_ung'] for c in h)} von {sum(c['ung'] for c in h)} Instanzen aus sechs Zellen")
    assert len(h) == 6


@pytest.mark.parametrize("art", ["LO", "CJLOSS"])
def test_d50_tabelle_und_randzeilen(art):
    for n in T.ns_gitter():
        da(TX.bereich(T.d50(n, art)))


def test_d50_faellt_in_jedem_schritt_und_raster_angaben():
    for art in ("LO", "CJLOSS"):
        assert [k for _, _, k in T.d50_schritte(art)] == ["fällt"] * 3
    meta = T.gitter()["meta"]
    assert [meta["instanzen_haupt"][str(n)] for n in (20, 30, 40, 50)] == [60, 60, 50, 40]
    da("16 Dichtepunkte von 0,3 bis 1,5; 60, 60, 50, 40 Instanzen je Zelle")
    assert all(len(T.zellen_von(n)) == 16 for n in (20, 30, 40, 50)) and T.zellen_von(20)[0]["d_soll"] == 0.3 and T.zellen_von(20)[-1]["d_soll"] == 1.5
    assert meta["instanzen_erweiterung"] == {"60": 20, "70": 12} and all(len(T.zellen_von(n)) == 8 for n in (60, 70))
    da("20 bzw. 12 Instanzen, 8 Dichtepunkte")
    assert T.d50(50, "CJLOSS") is not None and meta["bootstrap"] == 400
    da("Bootstrap mit 400 Wiederholungen")


def test_paarvergleiche_zaehlung():
    alle = T.paarvergleiche()
    haupt = [k for n, _, _, k in alle if n in (20, 30, 40, 50)]
    rand = [k for n, _, _, k in alle if n in (60, 70)]
    gleich = ("beide lösen alle", "beide scheitern", "gleich")

    def vier(kat):
        return (kat.count("CJLOSS besser"), kat.count("LO besser"), kat.count("kein Unterschied erkennbar"), sum(kat.count(g) for g in gleich))

    assert len(haupt) == 64 and len(rand) == 16
    a, b, c, d = vier(haupt)
    da(f"von 64 Zellen in {a} „CJLOSS besser“, in {b} „LO besser“, in {c} kein Unterschied erkennbar, in {d} beide gleich")
    da("in den 16 Randzellen " + ", ".join(str(x) for x in vier(rand)))
    assert (a, b) == (33, 0)


def test_delta():
    d = T.delta()
    zs = {z_["delta"]: z_ for z_ in d["zellen"]}
    assert d["meta"]["n"] == 30 and d["meta"]["m"] == 60 and abs(d["meta"]["n"] / zs["99/100"]["b"] - 0.7) < 0.01
    da("n = 30, d ≈ 0,70, 60 Instanzen")
    da(f"bei δ = 0,75 in {zs['3/4']['CJLOSS']['pl']}, bei 0,90 in {zs['9/10']['CJLOSS']['pl']}, bei 0,99 in {zs['99/100']['CJLOSS']['pl']} Instanzen; "
       f"LO in {zs['3/4']['LO']['pl']}, {zs['9/10']['LO']['pl']} und {zs['99/100']['LO']['pl']}")


def test_gegenfall_oberhalb_d_gleich_1():
    c20 = zelle(20, 16)
    assert c20["d_soll"] == 1.25
    da(f"bei n = 20, d = 1,25 findet CJLOSS in {c20['CJLOSS']['irg']} von 60 Instanzen irgendeine Lösung, aber nur in {c20['CJLOSS']['pl']} die eingesetzte "
       f"({c20['eindeutig']} von 60 Instanzen haben genau eine Lösung)")
    c30 = zelle(30, 20)
    assert c30["d_soll"] == 1.5
    da(f"bei n = 30, d = 1,50 in {c30['CJLOSS']['irg']} gegen {c30['CJLOSS']['pl']}")
    a, b = zelle(30, 27), zelle(40, 36)
    da(f"(n = 30: {a['CJLOSS']['irg']} von 60 bei d = 1,11, {c30['CJLOSS']['irg']} von 60 bei 1,50; n = 40: {b['CJLOSS']['irg']} von 50 bei 1,11, {zelle(40, 27)['CJLOSS']['irg']} von 50 bei 1,48; n = 50: nie)")
    assert all(c["CJLOSS"]["irg"] == 0 for c in T.zellen_von(50) if c["n"] / c["b"] >= 0.89)         # „n = 50: nie“: CJLOSS findet bei d ≥ 0,89 nichts
    assert zelle(50, 33)["LO"]["irg"] == 1                                                              # nur LO, einmal, bei d = 1,5: steht nicht als Anstieg
    assert [c["eindeutig"] for c in (c20, c30)] == [0, 0]
    # Kernbotschaft: „ab d = 1,25 in höchstens 16 von 60“ (n = 20, 30); „bei n = 40 kaum noch eine, bei n = 50 keine“
    da("ab d = 1,25 in höchstens 16 von 60")
    ab125 = [c["CJLOSS"]["pl"] for n in (20, 30) for c in T.zellen_von(n) if c["n"] / c["b"] >= 1.25 and c["m"] == 60]
    assert max(ab125) == 16 and len(ab125) == 4
    assert max(c["CJLOSS"]["irg"] for c in T.zellen_von(40) if c["n"] / c["b"] >= 1.11) == 13           # 13 von 50: „kaum noch eine“
    assert [zelle(20, 18)["CJLOSS"]["irg"], zelle(30, 27)["CJLOSS"]["irg"], zelle(30, 24)["CJLOSS"]["irg"]] == [56, 31, 44]   # meist: n = 20 ab 1,11, n = 30 ab 1,25


def test_kosten():
    k = T.kosten()
    l = {r["n"]: r for r in k["lll_d05"]}
    m = {r["n"]: r for r in k["mitm_d08"]}
    l8 = {r["n"]: r for r in k["lll_d08"]}
    da(f"n = 20 etwa {z(l[20]['median'], 4)} s bei {TX.gross(l[20]['tausch_median'])} Vertauschungen, n = 50 etwa {z(l[50]['median'], 3)} s bei {TX.gross(l[50]['tausch_median'])}, "
       f"n = 80 etwa {z(l[80]['median'], 2)} s bei {TX.gross(l[80]['tausch_median'])}")
    da(f"n = 40 etwa {z(m[40]['median'], 3)} s, n = 44 etwa {z(m[44]['median'], 3)} s")
    da(f"ist LLL im Median etwas schneller (etwa {z(l8[40]['median'], 3)} s; die Zeitbänder überlappen)")
    assert l8[40]["min"] < m[40]["min"] and l8[40]["max"] > m[40]["min"] and m[40]["min"] < l8[40]["max"]        # Bänder überlappen
    da("bei n = 70 und 80 findet die LLL bei d = 0,5 schon nichts mehr (0 von 3 Läufen), bei n = 60 3 von 4")
    assert [(l[n]["erfolg_eingesetzte"], l[n]["m"]) for n in (60, 70, 80)] == [(3, 4), (0, 3), (0, 3)]
    da("ein frischer Zufalls-Seed mit 100 Instanzen gab 41 von 100")      # Zitat der unabhängigen Prüfung (Seed-Bereich 901000), hier nicht neu gerechnet
    assert l8[40]["median"] < m[40]["median"]
    c = min(T.zellen_von(40), key=lambda c: abs(c["n"] / c["b"] - 0.8))
    da(f"im Raster {c['CJLOSS']['pl']} von {c['m']} Instanzen bei d = {z(c['n'] / c['b'], 2)}")
    assert all(r["gefunden"] == r["m"] for r in k["mitm_d08"])
    da(f"bei n = 40 und 44 fand LLL in den Zeitläufen keine eingesetzte Lösung ({l8[40]['erfolg_eingesetzte']} von {l8[40]['m']}, {l8[44]['erfolg_eingesetzte']} von {l8[44]['m']}), bei n = 30 {l8[30]['erfolg_eingesetzte']} von {l8[30]['m']}")
    assert l8[40]["erfolg_eingesetzte"] == l8[44]["erfolg_eingesetzte"] == 0
    assert "3 bis 7 Läufe" in README and min(r["m"] for r in k["lll_d05"] + k["mitm_d08"]) == 3 and max(r["m"] for r in k["lll_d05"] + k["mitm_d08"]) == 7


def test_kappa():
    k = T.kappa()
    ns = sorted(int(n) for n in k["kappa50"])
    da("0,905 (n = 12), 0,905 (16), 0,918 (20), 0,931 (24), 0,938 (28), 0,936 (32)")
    assert [z(k["kappa50"][str(n)]["kappa50"], 3) for n in ns] == ["0,905", "0,905", "0,918", "0,931", "0,938", "0,936"]
    kat = {(s["von"], s["nach"]): s["kategorie"] for s in k["schritte"]}
    assert [p for p, c in kat.items() if c == "steigt"] == [(16, 20), (24, 28)]
    assert [p for p, c in kat.items() if c == "nicht unterscheidbar"] == [(12, 16), (20, 24), (28, 32)]
    da("steigt von 16 auf 20 und von 24 auf 28; die Schritte 12 → 16, 20 → 24 und 28 → 32 sind einzeln nicht unterscheidbar")
    assert k["meta"]["m"] == 300
    da("300 Instanzen je Zelle")


def test_kk_und_greedy():
    kk = T.kk()
    b160 = next(r for r in kk["B"] if r["n"] == 160)
    da(f"Median des Unterschieds Greedy {TX.gross(b160['median_greedy'])}, KK {TX.gross(b160['median_kk'])}, Median der Verhältnisse je Instanz {TX.gross(b160['median_verhaeltnis'])}, "
       f"KK besser in {b160['besser']} von {b160['m']}")
    n20 = next(r for r in kk["B"] if r["n"] == 20)
    da(f"KK gleich dem Optimum in {n20['kk_gleich_exakt']} von {n20['m']}")
    b = {r["n"]: r for r in kk["B"]}
    a = {r["n"]: r for r in kk["A"]}
    bis32 = [b[n]["schlechter"] for n in (10, 16, 20, 24, 28, 32)]
    da(f"in höchstens {max(bis32)} von 300")
    assert max(bis32) == b[16]["schlechter"] and b[24]["m"] == b[28]["m"] == 200 and b[32]["m"] == 150 and b[10]["m"] == b[16]["m"] == b[20]["m"] == 300
    da(f"{b[10]['schlechter']}, {b[16]['schlechter']}, {b[20]['schlechter']} von 300 für n = 10, 16, 20; {b[24]['schlechter']}, {b[28]['schlechter']} von 200 für n = 24, 28; {b[32]['schlechter']} von 150 für n = 32")
    assert b[80]["schlechter"] == b[160]["schlechter"] == 0
    da(f"bei b = 16 in {a[10]['schlechter']} von 300 (n = 10) und {a[20]['schlechter']} von 300 (n = 20)")


def test_halbsumme():
    h = {(c["n"], c["d_soll"]): c for c in T.halb()["zellen"]}
    kat = [V.verdikt_halb(c["ung"], c["ger"], c["ex_ung"], c["cj_ung"], c["lo_ung"], c["nur_C"], c["nur_L"]).kategorie for c in h.values()]
    da(f"LO besser in {kat.count('LO besser')} Zellen, CJLOSS besser in {kat.count('CJLOSS besser')} (n = 40, d = 1,5: {h[(40, 1.5)]['cj_ung']} gegen {h[(40, 1.5)]['lo_ung']} Erfolge, "
       f"nur CJLOSS {h[(40, 1.5)]['nur_C']}, nur LO {h[(40, 1.5)]['nur_L']}), kein Unterschied erkennbar in {kat.count('kein Unterschied erkennbar')}")
    assert kat.count("CJLOSS besser") == 1 and kat[-1] == "CJLOSS besser"
    da(f"n = 20, d = 1,25: {h[(20, 1.25)]['cj_ung']} gegen {h[(20, 1.25)]['lo_ung']}; n = 20, d = 1,5: {h[(20, 1.5)]['cj_ung']} gegen {h[(20, 1.5)]['lo_ung']}; "
       f"n = 30: {h[(30, 1.25)]['cj_ung']} gegen {h[(30, 1.25)]['lo_ung']} und {h[(30, 1.5)]['cj_ung']} gegen {h[(30, 1.5)]['lo_ung']}")
    da(f"CJLOSS {sum(c['cj_ung'] for c in h.values())} von {sum(c['ung'] for c in h.values())} Instanzen, LO {sum(c['lo_ung'] for c in h.values())}")
    assert T.halb()["meta"]["m"] == 300
    da("(300 Instanzen je Zelle, gepaart auf Instanzen mit ungerader Summe)")
    da(f"davon {h[(40, 1.5)]['cj_ung']} bei n = 40, d = 1,5, wo es vorn liegt")
    assert all(h[k]["lo_ung"] > h[k]["cj_ung"] for k in h if k[0] in (20, 30))                  # „LO liegt bei n = 20 und 30 vorn“
    anteile = [(c["ex_ger"], c["ger"]) for c in h.values()] + [(c["ex_ung"], c["ung"]) for c in h.values()]
    kleinster = min(anteile, key=lambda t: t[0] / t[1])
    assert kleinster == (h[(20, 1.25)]["ex_ger"], h[(20, 1.25)]["ger"]) == (122, 136)
    da("n = 20, d = 1,25 bei gerader Summe (122 von 136 Instanzen)")


def test_zeitschaetzer_verhaeltnisse():
    import json

    daten = json.loads((Path(__file__).resolve().parent.parent / "daten" / "tsg_zeit_schaetzer.json").read_text(encoding="utf-8"))
    v = [e["verhaeltnis"] for e in daten.values()]
    assert all(0.5 <= x <= 2 for x in v)                                   # Regel: Schätzung ÷ gemessen zwischen 0,5 und 2
    da(f"0,83 bis 1,03")
    assert (min(v), max(v)) == (0.83, 1.03)
    da(f"{z(daten['V1']['verhaeltnis'], 2)} (Voreinstellung „Das Gitter kippt“), {z(daten['V3']['verhaeltnis'], 2)} („Leichter Bereich“), schwerster Fall (n = 40) {z(daten['n40_zwei_punkte']['verhaeltnis'], 2)}")


def test_korrekturen_neu_gemessene_werte():
    """Die Zahlen hinter „neu“ im Abschnitt Korrekturen sind dieselben wie in der Tabelle der Befunde."""
    d = {(n, a): T.d50(n, a)[1] for n in (20, 30, 40, 50) for a in ("LO", "CJLOSS")}
    da("neu LO " + " / ".join(z(d[(n, 'LO')], 3) for n in (20, 30, 40, 50)) + ", CJLOSS " + " / ".join(z(d[(n, 'CJLOSS')], 3) for n in (20, 30, 40, 50)))
    k = T.kappa()["kappa50"]
    da("neu " + " / ".join(z(k[str(n)]["kappa50"], 3) for n in (12, 16, 20, 24, 28, 32)))
    c20 = zelle(20, 16)
    da(f"neu {c20['CJLOSS']['irg']} / {c20['CJLOSS']['pl']} / **{c20['eindeutig']}**")
    h = {(c["n"], c["d_soll"]): c for c in T.halb()["zellen"]}
    da(f"neu {sum(c['cj_ung'] for c in h.values())} von {sum(c['ung'] for c in h.values())}, n = 40, d = 1,5: {h[(40, 1.5)]['cj_ung']} gegen {h[(40, 1.5)]['lo_ung']}")


def test_readme_grundform():
    for abschnitt in ("## Kernfrage", "## Modell", "## Methodik", "## Befunde (gemessen, keine Behauptungen)", "## Ehrliche Grenzen", "## Befunde und Korrekturen gegenüber dem Plan",
                      "## Verifikation", "## Dateistruktur", "## Bewusst nicht umgesetzt", "## Lokal ausführen", "## Urheberschaft"):
        assert abschnitt in README, abschnitt
    assert "TODO" not in README and "geplant" not in README and "folgt" not in README.lower().replace("folgt aus", "")
    assert "github.com/sebastianhanisch-net/teilsumme-gitter-demo" in README and "sebastianhanisch-teilsumme-gitter-demo" in README
    assert "Zufalls-Seed" in README and "Saatwert" not in README and "Schwanz" not in README
    for dazu in ("rucksack-mehrdimensional-demo", "rucksack-mehrfachauswahl-demo", "rucksack-quadratisch-demo"):
        assert dazu not in README, f"{dazu}: Nachbarn der Linie nicht verlinken oder ankündigen"


def test_delta_korrekturzeile():
    zs = {z_["delta"]: z_ for z_ in T.delta()["zellen"]}
    da(f"CJLOSS {zs['99/100']['CJLOSS']['pl']}, {zs['9/10']['CJLOSS']['pl']}, {zs['3/4']['CJLOSS']['pl']}, LO {zs['99/100']['LO']['pl']}, {zs['9/10']['LO']['pl']}, {zs['3/4']['LO']['pl']} (δ = 0,99, 0,90, 0,75)")
    da(f"LO {zs['99/100']['LO']['pl']} von 60 gegen 13 von 20")
