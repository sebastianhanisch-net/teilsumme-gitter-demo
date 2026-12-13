"""Erzeugt die eingefrorenen Tabellen der Demo (daten/*.json) aus den Rechenkernen; `--check` prüft sie gegen eine Neuberechnung.

Aufruf (mit dem Python des Test-venv, ein Prozess, OMP_NUM_THREADS=1):
    tools/tsg_make_tables.py gitter     # Experiment 2/3: Raster n = 20 … 70 × Dichte, beide Gitter, d50 mit Bootstrap   (rund 12 Minuten)
    tools/tsg_make_tables.py halb       # Experiment 5: Ziel „halbe Summe“, n = 20, 30, 40                           (rund 1 Minute)
    tools/tsg_make_tables.py kappa      # Experiment 4: Anteil perfekter Aufteilungen gegen κ = b/n, κ50 mit Bootstrap (rund 3 Minuten)
    tools/tsg_make_tables.py kk         # Experiment 4: Karmarkar–Karp gegen Greedy gegen exakt                        (rund 1 Minute)
    tools/tsg_make_tables.py delta      # Experiment 2: LLL-Parameter δ = 3/4, 9/10, 99/100 an n = 30, d = 0,7           (rund 10 Sekunden)
    tools/tsg_make_tables.py kosten     # Experiment 3: Vertauschungen, DP-Zellen, MITM-Summen, Zeitbänder
    tools/tsg_make_tables.py --check    # rechnet kleine Zellen neu und vergleicht (kein Zeitvergleich)

Zufalls-Seed-Bereiche (Mess-Seeds ab 100000, getrennt von den Abstimm-Seeds ab 9000 der Seite):
    Gitter 101000, Gitter-Erweiterung 101700, KK mit b = 16: 103001, KK mit b = 40: 103002, κ-Raster 103003, Zeit 104000/104001, Halbsumme 105800, Bootstrap 100500.
Entscheidungsregeln stehen in tsg_verdikt.py (vorab festgelegt); hier wird nur gerechnet und gespeichert. Zeiten sind Bänder (Rechner belastet, Plattform)."""

import json
import os
import statistics
import sys
import time

os.environ.setdefault("OMP_NUM_THREADS", "1")
WURZEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, WURZEL)

import tsg_exakt as X  # noqa: E402
import tsg_experimente as E  # noqa: E402
import tsg_gitter as G  # noqa: E402
import tsg_instanz as I  # noqa: E402
from tsg_rng import mix_seed  # noqa: E402

DATEN = os.path.join(WURZEL, "daten")

BEREICH_GITTER, BEREICH_ERW = 101000, 101700
BEREICH_KK_A, BEREICH_KK_B, BEREICH_KAPPA = 103001, 103002, 103003
BEREICH_ZEIT = 104000
BEREICH_HALB = 105800
BEREICH_BOOT = 100500
BEREICH_DELTA = 106000
DELTA_N, DELTA_D, DELTA_M, DELTA_WERTE = 30, 0.7, 60, ((3, 4), (9, 10), (99, 100))

DICHTEN_HAUPT = [0.3, 0.4, 0.5, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1.0, 1.1, 1.25, 1.5]
HAUPT = [(20, 60), (30, 60), (40, 50), (50, 40)]          # (n, Instanzen je Zelle)
ERW = [(60, 20, [0.3, 0.35, 0.4, 0.45, 0.5, 0.55, 0.6, 0.7]), (70, 12, [0.3, 0.35, 0.4, 0.45, 0.5, 0.55, 0.6, 0.7])]
HALB_N = (20, 30, 40)
HALB_D = (1.25, 1.5)
HALB_M = 300
KAPPA_N = (12, 16, 20, 24, 28, 32)
KAPPA_GRID = [0.5, 0.625, 0.75, 0.8, 0.85, 0.9, 0.95, 1.0, 1.05, 1.1, 1.25, 1.5]
KAPPA_M = 300
KK_A = [(10, 300), (20, 300), (40, 300), (80, 200), (160, 100)]                       # b = 16
KK_B = [(10, 300), (16, 300), (20, 300), (24, 200), (28, 200), (32, 150), (80, 300), (160, 300)]   # b = 40
KK_B_EXAKT_BIS = 32


def speichere(name, daten):
    os.makedirs(DATEN, exist_ok=True)
    pfad = os.path.join(DATEN, name)
    with open(pfad, "w", encoding="utf-8", newline="\n") as f:
        json.dump(daten, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    print("geschrieben:", pfad, flush=True)


def lade(name):
    with open(os.path.join(DATEN, name), encoding="utf-8") as f:
        return json.load(f)


def d50_je_n(zellen):
    """d50 (Ziel „eingesetzte“ und „irgendeine“) je n und Gitter mit Bootstrap (400 Wiederholungen, Median [p10, p90])."""
    aus = []
    for n in sorted({z["n"] for z in zellen}):
        reihe = sorted((z for z in zellen if z["n"] == n), key=lambda z: z["n"] / z["b"])
        dichten = [z["n"] / z["b"] for z in reihe]
        ms = [z["m"] for z in reihe]
        for ai, art in enumerate(G.ARTEN):
            for zi, ziel in enumerate(("pl", "irg")):
                erfolge = [z[art][ziel] for z in reihe]
                r = E.d50_mit_bootstrap(dichten, erfolge, ms, mix_seed(BEREICH_BOOT, n, ai, zi))
                eintrag = {"n": n, "art": art, "ziel": "eingesetzte" if ziel == "pl" else "irgendeine"}
                if r is None:
                    eintrag.update({"d50": None})
                else:
                    est, med, lo, hi, nie = r
                    eintrag.update({"d50": est, "boot_median": med, "p10": lo, "p90": hi, "nie": nie})
                aus.append(eintrag)
    return aus


def gitter():
    zellen = []
    t0 = time.perf_counter()
    plan = [(n, m, DICHTEN_HAUPT, BEREICH_GITTER) for n, m in HAUPT] + [(n, m, ds, BEREICH_ERW) for n, m, ds in ERW]
    pruefungen = 0
    for n, m, dichten, bereich in plan:
        for d in dichten:
            z = E.gitter_zelle(n, d, m, bereich, zaehle=True, zeit=True)
            z["bereich"] = bereich
            pruefungen += z.pop("pruefungen")
            zellen.append(z)
            print(f"n={n} b={z['b']} d={d}: CJLOSS {z['CJLOSS']['pl']}/{m}, LO {z['LO']['pl']}/{m}; {time.perf_counter() - t0:.0f} s", flush=True)
    meta = {"delta": "99/100", "N": "isqrt(n)+2", "ziel": "gepflanzt", "bereiche": [BEREICH_GITTER, BEREICH_ERW], "bereich_bootstrap": BEREICH_BOOT,
            "bootstrap": 400, "instanzen_haupt": dict(HAUPT), "instanzen_erweiterung": {n: m for n, m, _ in ERW}, "pruefungen": pruefungen,
            "laufzeit_s": round(time.perf_counter() - t0), "hinweis": "Zeiten sind Bänder (belasteter Rechner), nicht Teil der Aussagen"}
    speichere("tsg_gitter.json", {"meta": meta, "zellen": zellen, "d50": d50_je_n(zellen)})
    print(f"GESAMT: {pruefungen} Prüfungen, 0 Fehler (Abbruch bei jeder verletzten Prüfung)")


def halb():
    t0 = time.perf_counter()
    zellen = []
    for n in HALB_N:
        for d in HALB_D:
            z = E.halb_zelle(n, d, HALB_M, BEREICH_HALB)
            zellen.append(z)
            print(f"n={n} d={d}: ungerade {z['ung']}, LO {z['lo_ung']}, CJLOSS {z['cj_ung']}, nur CJLOSS {z['nur_C']}, nur LO {z['nur_L']}", flush=True)
    speichere("tsg_halb.json", {"meta": {"bereich": BEREICH_HALB, "m": HALB_M, "delta": "99/100", "laufzeit_s": round(time.perf_counter() - t0)}, "zellen": zellen})


def kk():
    t0 = time.perf_counter()
    aus = {"A": [], "B": []}
    for n, m in KK_A:
        aus["A"].append(E.kk_zelle(n, 16, m, BEREICH_KK_A, exakt=n <= 20))
        print("KK b=16", n, flush=True)
    for n, m in KK_B:
        aus["B"].append(E.kk_zelle(n, 40, m, BEREICH_KK_B, exakt=n <= KK_B_EXAKT_BIS))
        print("KK b=40", n, flush=True)
    speichere("tsg_kk.json", {"meta": {"bereiche": {"A": BEREICH_KK_A, "B": BEREICH_KK_B}, "b": {"A": 16, "B": 40}, "laufzeit_s": round(time.perf_counter() - t0)}, **aus})


def kappa():
    t0 = time.perf_counter()
    zellen = []
    for n in KAPPA_N:
        for b in sorted({max(2, int(round(kg * n))) for kg in KAPPA_GRID}):
            z = E.perfekt_zelle(n, b, KAPPA_M, BEREICH_KAPPA)
            zellen.append(z)
        print(f"κ n={n} fertig nach {time.perf_counter() - t0:.0f} s", flush=True)
    kappa50 = {}
    for n in KAPPA_N:
        reihe = sorted((z for z in zellen if z["n"] == n), key=lambda z: z["kappa"])
        xs = [z["kappa"] for z in reihe]
        ms = [z["m"] for z in reihe]
        ks = [z["perfekt"] for z in reihe]
        est = E.schnitt_von_oben(xs, [k / m for k, m in zip(ks, ms)])
        med, lo, hi, nie = E.bootstrap_schnitt(xs, ks, ms, 400, mix_seed(BEREICH_BOOT, n, 9), E.schnitt_von_oben)
        kappa50[str(n)] = {"kappa50": est, "boot_median": med, "p10": lo, "p90": hi}
    raster = {}
    for n in KAPPA_N:
        reihe = sorted((z for z in zellen if z["n"] == n), key=lambda z: z["kappa"])
        raster[n] = ([z["kappa"] for z in reihe], [z["perfekt"] for z in reihe], KAPPA_M)
    schritte = E.kappa_schritte(raster, 1000, mix_seed(BEREICH_BOOT, 99))
    schritte["schaetzung"] = {str(n): v for n, v in schritte["schaetzung"].items()}
    speichere("tsg_kappa.json", {"meta": {"bereich": BEREICH_KAPPA, "m": KAPPA_M, "kappa_raster": KAPPA_GRID, "bootstrap_schritte": 1000, "laufzeit_s": round(time.perf_counter() - t0)},
                                 "zellen": zellen, "kappa50": kappa50, "schritte": schritte["schritte"], "schaetzung": schritte["schaetzung"]})


def delta():
    """LLL-Parameter δ: beide Gitter auf denselben Instanzen (n = 30, d = 0,7) bei δ = 3/4, 9/10, 99/100."""
    t0 = time.perf_counter()
    zellen = []
    for dnum, dden in DELTA_WERTE:
        z = E.gitter_zelle(DELTA_N, DELTA_D, DELTA_M, BEREICH_DELTA, zaehle=True, dnum=dnum, dden=dden)
        z["delta"] = f"{dnum}/{dden}"
        z.pop("pruefungen")
        zellen.append(z)
        print(f"δ = {dnum}/{dden}: CJLOSS {z['CJLOSS']['pl']}/{DELTA_M}, LO {z['LO']['pl']}/{DELTA_M}", flush=True)
    speichere("tsg_delta.json", {"meta": {"bereich": BEREICH_DELTA, "n": DELTA_N, "d": DELTA_D, "m": DELTA_M, "laufzeit_s": round(time.perf_counter() - t0)}, "zellen": zellen})


def kosten():
    """Zeitbänder: LLL (CJLOSS, d = 0,5) gegen n, MITM (d = 0,8) und LLL bei d = 0,8. Die Zähler (Vertauschungen) stehen in tsg_gitter.json."""
    t0 = time.perf_counter()
    lll_reihe, mitm_reihe, lll08 = [], [], []
    for n, m in ((20, 7), (30, 7), (40, 7), (50, 5), (60, 4), (70, 3), (80, 3)):
        b = I.bits_fuer_dichte(n, 0.5)
        zeiten, tausch, erfolg = [], [], 0
        for nummer in range(m):
            inst = I.erzeuge(n, b, nummer, BEREICH_ZEIT, "gepflanzt")
            t = time.perf_counter()
            r = G.loese(list(inst.a), inst.s, "CJLOSS")
            zeiten.append(time.perf_counter() - t)
            tausch.append(r.vertauschungen)
            erfolg += r.erfolg and r.loesung == inst.x
        lll_reihe.append({"n": n, "b": b, "m": m, "median": statistics.median(zeiten), "min": min(zeiten), "max": max(zeiten), "tausch_median": statistics.median(tausch), "erfolg_eingesetzte": erfolg})
        print("LLL", lll_reihe[-1], flush=True)
    for n, m in ((30, 5), (34, 5), (38, 5), (40, 5), (42, 3), (44, 3)):
        b = I.bits_fuer_dichte(n, 0.8)
        zeiten, anzahl_ok, ziele = [], 0, []
        for nummer in range(m):
            inst = I.erzeuge(n, b, nummer, BEREICH_ZEIT + 1, "gepflanzt")
            assert sum(inst.a) < (1 << 62)
            t = time.perf_counter()
            z = X.zaehle_loesungen(list(inst.a), inst.s)
            zeiten.append(time.perf_counter() - t)
            anzahl_ok += z >= 1
            ziele.append(inst.s)
        s_med = int(statistics.median(ziele))
        mitm_reihe.append({"n": n, "b": b, "m": m, "median": statistics.median(zeiten), "min": min(zeiten), "max": max(zeiten), "summen": X.mitm_summen(n), "gefunden": anzahl_ok,
                           "ziel_median": s_med, "dp_zellen": X.dp_zellen(n, s_med)})
        print("MITM", mitm_reihe[-1], flush=True)
    for n, m in ((30, 5), (40, 5), (44, 3)):
        b = I.bits_fuer_dichte(n, 0.8)
        zeiten, erfolg = [], 0
        for nummer in range(m):
            inst = I.erzeuge(n, b, nummer, BEREICH_ZEIT + 1, "gepflanzt")
            t = time.perf_counter()
            r = G.loese(list(inst.a), inst.s, "CJLOSS")
            zeiten.append(time.perf_counter() - t)
            erfolg += r.erfolg and r.loesung == inst.x
        lll08.append({"n": n, "b": b, "m": m, "median": statistics.median(zeiten), "min": min(zeiten), "max": max(zeiten), "erfolg_eingesetzte": erfolg})
        print("LLL d=0,8", lll08[-1], flush=True)
    speichere("tsg_kosten.json", {"meta": {"bereich": BEREICH_ZEIT, "hinweis": "Zeiten sind Bänder (belasteter Rechner, Python-LLL gegen numpy-MITM), nicht Teil der Aussagen",
                                           "laufzeit_s": round(time.perf_counter() - t0)}, "lll_d05": lll_reihe, "mitm_d08": mitm_reihe, "lll_d08": lll08})


def pruefe_tabellen():
    """`--check`: kleine Zellen neu rechnen und mit den eingefrorenen Werten vergleichen (Zeiten ausgenommen); Aufbau und Summen prüfen."""
    fehler = []
    n_pruef = 0

    def pruefe(ok, text):
        nonlocal n_pruef
        n_pruef += 1
        if not ok:
            fehler.append(text)

    g = lade("tsg_gitter.json")
    for z in g["zellen"]:
        if z["n"] == 20 and z["d_soll"] in (0.5, 1.0, 1.25):
            neu = E.gitter_zelle(z["n"], z["d_soll"], z["m"], z["bereich"], zaehle=True)
            for art in G.ARTEN:
                pruefe(neu[art]["pl"] == z[art]["pl"] and neu[art]["irg"] == z[art]["irg"], f"Gitter n=20 d={z['d_soll']} {art}")
            pruefe((neu["nur_C"], neu["nur_L"], neu["eindeutig"], neu["uebersprungen"]) == (z["nur_C"], z["nur_L"], z["eindeutig"], z["uebersprungen"]), f"Gitter n=20 d={z['d_soll']} gepaart")
    h = lade("tsg_halb.json")
    z = h["zellen"][0]
    neu = E.halb_zelle(z["n"], z["d_soll"], z["m"], h["meta"]["bereich"])
    pruefe(neu == z, "Halbsumme n=20 d=1,25")
    k = lade("tsg_kappa.json")
    z = next(c for c in k["zellen"] if c["n"] == 12 and c["b"] == 11)
    pruefe(E.perfekt_zelle(12, 11, z["m"], k["meta"]["bereich"]) == z, "κ n=12 b=11")
    kk_ = lade("tsg_kk.json")
    z = kk_["B"][2]
    pruefe(E.kk_zelle(z["n"], 40, z["m"], kk_["meta"]["bereiche"]["B"], exakt=True) == z, "KK n=20 b=40")
    dl = lade("tsg_delta.json")
    z = dl["zellen"][0]
    neu = E.gitter_zelle(dl["meta"]["n"], dl["meta"]["d"], dl["meta"]["m"], dl["meta"]["bereich"], zaehle=True, dnum=3, dden=4)
    for art in G.ARTEN:
        pruefe(neu[art]["pl"] == z[art]["pl"] and neu[art]["irg"] == z[art]["irg"], f"δ = 3/4 {art}")
    pruefe((neu["nur_C"], neu["nur_L"], neu["b"]) == (z["nur_C"], z["nur_L"], z["b"]), "δ = 3/4 gepaart")
    print(f"GESAMT: {n_pruef} Prüfungen, {len(fehler)} Fehler")
    for f in fehler:
        print("FEHLER:", f)
    return not fehler


def main():
    wahl = sys.argv[1] if len(sys.argv) > 1 else ""
    if wahl == "--check":
        sys.exit(0 if pruefe_tabellen() else 1)
    funktionen = {"gitter": gitter, "halb": halb, "kappa": kappa, "kk": kk, "delta": delta, "kosten": kosten}
    if wahl == "alle":
        for f in funktionen.values():
            f()
    elif wahl in funktionen:
        funktionen[wahl]()
    else:
        print(__doc__)
        sys.exit(2)


if __name__ == "__main__":
    main()
