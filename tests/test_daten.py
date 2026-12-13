"""Die eingefrorenen Tabellen (daten/*.json): innere Stimmigkeit (Zähler, Identitäten, d50 aus den Zellen neu gerechnet) und Neurechnung kleiner Zellen (`tools/tsg_make_tables.py --check`).

Die Tabellen sind Rechenergebnisse mit festen Zufalls-Seed-Bereichen; die Tests prüfen sie auf Widersprüche, nicht auf Zeiten."""

import importlib.util
import json
from pathlib import Path

import pytest

import tsg_experimente as E
import tsg_tabellen as T
from tsg_rng import mix_seed

WURZEL = Path(__file__).resolve().parent.parent


def test_gitter_zellen_zaehler_und_identitaeten():
    g = T.gitter()
    assert g["zellen"] and g["meta"]["delta"] == "99/100" and g["meta"]["bootstrap"] == 400
    for c in g["zellen"]:
        m = c["m"]
        for art in ("LO", "CJLOSS"):
            assert 0 <= c[art]["pl"] <= c[art]["irg"] <= m, (c["n"], c["b"])
        assert c["CJLOSS"]["pl"] - c["LO"]["pl"] == c["nur_C"] - c["nur_L"]            # gepaarte Zähler gegen die Quoten
        assert 0 <= c["nur_C"] <= c["CJLOSS"]["pl"] and 0 <= c["nur_L"] <= c["LO"]["pl"]
        assert c["eindeutig"] is None or 0 <= c["eindeutig"] <= m
        assert c["uebersprungen"] >= 0 and c["b"] >= 2 and abs(c["n"] / c["b"] - c["d_soll"]) < 0.1 * c["d_soll"] + 0.02
        assert c["LO"]["tausch"] > 0 and c["CJLOSS"]["tausch"] > 0 and c["LO"]["zeit"] > 0


def test_gitter_raster_ist_vollstaendig_und_dichten_aufsteigend():
    g = T.gitter()
    haupt = {int(k): v for k, v in g["meta"]["instanzen_haupt"].items()}
    for n, m in haupt.items():
        zellen = T.zellen_von(n)
        assert len(zellen) == 16 and all(c["m"] == m for c in zellen)
        bs = [c["b"] for c in zellen]
        assert bs == sorted(bs, reverse=True)                       # höhere Dichte = weniger Bits


def test_d50_aus_den_zellen_neu_gerechnet_und_bereiche_geordnet():
    g = T.gitter()
    for e in g["d50"]:
        zellen = T.zellen_von(e["n"])
        ds = [c["n"] / c["b"] for c in zellen]
        key = "pl" if e["ziel"] == "eingesetzte" else "irg"
        est = E.schnitt_von_links(ds, [c[e["art"]][key] / c["m"] for c in zellen])
        if e["d50"] is None:
            assert est is None
            continue
        assert est == pytest.approx(e["d50"], abs=1e-12)
        assert e["p10"] <= e["boot_median"] <= e["p90"] and ds[0] <= e["p10"] and e["p90"] <= ds[-1]


def test_d50_nachrechnen_des_bootstraps_mit_dem_festen_zufalls_seed():
    for e in T.gitter()["d50"]:
        if e["ziel"] != "eingesetzte" or e["d50"] is None or e["n"] not in (20, 30):
            continue
        zellen = T.zellen_von(e["n"])
        r = E.d50_mit_bootstrap([c["n"] / c["b"] for c in zellen], [c[e["art"]]["pl"] for c in zellen], [c["m"] for c in zellen], mix_seed(100500, e["n"], _ai(e["art"]), 0))
        assert r[1:4] == pytest.approx((e["boot_median"], e["p10"], e["p90"]))


def _ai(art):
    import tsg_gitter as G

    return G.ARTEN.index(art)


def test_halb_zellen():
    h = T.halb()
    assert len(h["zellen"]) == 6 and h["meta"]["m"] == 300
    for z in h["zellen"]:
        assert z["ung"] + z["ger"] == 300 and z["ex_ung"] <= z["ung"] and z["cj_ung"] <= z["ex_ung"] and z["lo_ung"] <= z["ex_ung"]
        assert z["cj_ung"] - z["lo_ung"] == z["nur_C"] - z["nur_L"] and z["nur_C"] <= z["cj_ung"] and z["nur_L"] <= z["lo_ung"]
        assert z["lo_ger"] <= z["ex_ger"] <= z["ger"]


def test_kappa_zellen_und_kappa50():
    k = T.kappa()
    for z in k["zellen"]:
        assert 0 <= z["perfekt"] <= z["m"] and abs(z["kappa"] - z["b"] / z["n"]) < 1e-12 and z["pruefungen"] >= 0
    for n, e in k["kappa50"].items():
        reihe = sorted((z for z in k["zellen"] if z["n"] == int(n)), key=lambda z: z["kappa"])
        est = E.schnitt_von_oben([z["kappa"] for z in reihe], [z["perfekt"] / z["m"] for z in reihe])
        assert est == pytest.approx(e["kappa50"], abs=1e-12) and e["p10"] <= e["boot_median"] <= e["p90"]
    ns = sorted(int(n) for n in k["kappa50"])
    assert [(s["von"], s["nach"]) for s in k["schritte"]] == list(zip(ns[:-1], ns[1:]))
    for s in k["schritte"]:
        assert s["kategorie"] in ("steigt", "fällt", "nicht unterscheidbar") and set(s["bereiche"]) == {"L", "G", "F"}


def test_kk_zellen():
    kk = T.kk()
    for serie, b in (("A", 16), ("B", 40)):
        assert kk["meta"]["b"][serie] == b
        for z in kk[serie]:
            assert z["b"] == b and z["besser"] + z["gleich"] + z["schlechter"] == z["m"]
            assert z["perfekt_kk"] <= z["m"] and z["perfekt_greedy"] <= z["m"]
            assert z["median_kk"] >= 0 and z["median_greedy"] >= 0
            if "perfekt_exakt" in z:
                assert z["perfekt_exakt"] >= z["perfekt_kk"] and z["perfekt_exakt"] >= z["perfekt_greedy"] and z["median_exakt"] <= z["median_kk"] and z["median_exakt"] <= z["median_greedy"]
                assert z["kk_gleich_exakt"] <= z["m"]


def test_kosten_zaehler_wachsen_mit_n():
    k = T.kosten()
    tausch = [r["tausch_median"] for r in k["lll_d05"]]
    assert tausch == sorted(tausch) and len(set(r["n"] for r in k["lll_d05"])) == len(k["lll_d05"])
    summen = [r["summen"] for r in k["mitm_d08"]]
    assert summen == sorted(summen)
    for r in k["mitm_d08"]:
        assert r["gefunden"] == r["m"]                  # Meet-in-the-middle findet bei gepflanzter Lösung immer
        assert r["dp_zellen"] == r["n"] * (r["ziel_median"] + 1)


def test_alle_json_dateien_mit_lf_und_ohne_nan():
    for p in (WURZEL / "daten").glob("tsg_*.json"):
        roh = p.read_bytes()
        assert b"\r" not in roh and roh.endswith(b"\n")
        json.loads(roh.decode("utf-8"), parse_constant=lambda c: pytest.fail(f"{c} in {p.name}"))


def test_make_tables_check_rechnet_kleine_zellen_neu_und_stimmt():
    spec = importlib.util.spec_from_file_location("tsg_make_tables", WURZEL / "tools" / "tsg_make_tables.py")
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    assert modul.pruefe_tabellen() is True
