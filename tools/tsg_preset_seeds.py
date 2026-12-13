"""Regel für die Voreinstellungen: Jede muss zeigen, was ihr Name und ihr Verdikt sagen. Nachgerechnet im Zufalls-Seed 9001 (Abstimm-Zufalls-Seed, der Standard der
Seite) und in den 20 Mess-Zufalls-Seeds 100001 bis 100020; eine Voreinstellung gilt als bestätigt, wenn die Erwartung in 9001 und in mindestens 18 von 20
Mess-Zufalls-Seeds zutrifft. Sonst wird sie geändert (der Name und die Reglerwerte), nie die Erwartung zurechtgesucht.

Erwartungen, VOR dem Lauf festgelegt (Quelle: Plan, Abschnitt „Experimente“, und die Rauschregeln in tsg_verdikt.py):
  V1 „Das Gitter kippt (n = 30)“:   LO kippt zwischen der ersten und zweiten Dichte (Index 1), CJLOSS zwischen der zweiten und dritten (Index 2), gepaart „CJLOSS besser“.
  V2 „Gegenfall d > 1 (n = 20)“:    für CJLOSS je Dichte „gleich“, „Gegenfall sichtbar“, „Gegenfall sichtbar“.
  V3 „Leichter Bereich (n = 20)“:   beide Gitter lösen alle Instanzen („beide lösen alle“).
  V4 „Karmarkar–Karp gegen Greedy (n = 160)“: Urteil „KK besser“.
  V5 „Gegenfall kleine Instanzen (n = 10)“:   Urteil „KK besser“ und mindestens eine Instanz, in der KK schlechter ist (der Satz nennt den Gegenfall).
  V6 „Falle: Gitter auf Partition (n = 20)“:  Urteil „LO besser“ und CJLOSS findet höchstens ein Zehntel der LO-Erfolge.
Zeiten: Median der Live-Rechenzeit je Voreinstellung über die 20 Mess-Zufalls-Seeds (Band, belasteter Rechner).
Schreibt daten/tsg_voreinstellungen.json. Aufruf (Test-venv, ein Prozess): tools/tsg_preset_seeds.py [V1 V2 …]"""

import json
import os
import statistics
import sys
import time

os.environ.setdefault("OMP_NUM_THREADS", "1")
WURZEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, WURZEL)

import tsg_constants as C  # noqa: E402
import tsg_evaluation as EV  # noqa: E402

STANDARD = 9001
MESS_SEEDS = list(range(100001, 100021))
NAMEN = {"V1": C.V1, "V2": C.V2, "V3": C.V3, "V4": C.V4, "V5": C.V5, "V6": C.V6}


def erwartung(kurz, name, seed):
    """(erfüllt, Beschreibung) der Voreinstellung `name` im Zufalls-Seed `seed`."""
    s = EV.settings_aus_preset(name, seed)
    if kurz in ("V1", "V2", "V3"):
        a = EV.analysiere_gitter(s)
        z = a.zellen
        beschr = "; ".join(f"d = {zz['n'] / zz['b']:.2f}: CJLOSS {zz['CJLOSS']['pl']}/{a.m} (irgendeine {zz['CJLOSS']['irg']}), LO {zz['LO']['pl']}/{a.m}" for zz in z)
        beschr += f"; {a.verdikt['vergleich'].kategorie}; Gegenfall {list(a.gegenfall)}; Instanzen {a.m}, Dichten {len(a.dichten)}, geändert {a.geaendert}"
        if kurz == "V1":
            return a.verdikt["lo"][0] == 1 and a.verdikt["cjloss"][0] == 2 and a.verdikt["vergleich"].kategorie == "CJLOSS besser", beschr
        if kurz == "V2":
            return list(a.gegenfall) == ["gleich", "Gegenfall sichtbar", "Gegenfall sichtbar"], beschr
        return a.verdikt["vergleich"].kategorie == "beide lösen alle", beschr
    if kurz in ("V4", "V5"):
        a = EV.analysiere_kk(s)
        beschr = a.verdikt.text
        if kurz == "V4":
            return a.verdikt.kategorie == "KK besser", beschr
        return a.verdikt.kategorie == "KK besser" and a.zelle["schlechter"] > 0 and "Gegenfall" in a.verdikt.text, beschr
    a = EV.analysiere_halb(s)
    z = a.zelle
    return a.verdikt.kategorie == "LO besser" and 10 * z["cj_ung"] <= z["lo_ung"], a.verdikt.text


def zeit_schaetzer():
    """Schätzung des Rechenbudgets gegen Messung (Verhältnis Schätzung ÷ gemessen; Regel: 0,5 bis 2). Fälle: V1, V3, schwerster Fall n = 40 mit zwei Punkten, n = 30 mit vier Dichten."""
    faelle = {
        "V1": EV.settings_aus_preset(C.V1),
        "V3": EV.settings_aus_preset(C.V3),
        "n40_zwei_punkte": EV.Settings(n1=40, dichten=(0.3, 0.5), m1=40, seed=STANDARD),
        "n40_vier_punkte": EV.Settings(n1=40, dichten=(0.3, 0.5, 0.8, 1.2), m1=40, seed=STANDARD),
        "n30_vier_dichten": EV.Settings(n1=30, dichten=(0.3, 0.5, 0.8, 1.2), m1=40, seed=STANDARD),
        "n20_vier_dichten": EV.Settings(n1=20, dichten=(0.3, 0.8, 1.25, 1.5), m1=40, seed=STANDARD),
    }
    ergebnis = {}
    for name, s in faelle.items():
        t0 = time.perf_counter()
        a = EV.analysiere_gitter(s)
        dt = time.perf_counter() - t0
        ergebnis[name] = {"schaetzung_s": round(a.schaetzung_s, 2), "gemessen_s": round(dt, 2), "verhaeltnis": round(a.schaetzung_s / dt, 2), "dichten": len(a.dichten), "instanzen": a.m, "geaendert": bool(a.geaendert)}
        print(name, ergebnis[name], flush=True)
    pfad = os.path.join(WURZEL, "daten", "tsg_zeit_schaetzer.json")
    with open(pfad, "w", encoding="utf-8", newline="\n") as f:
        json.dump(ergebnis, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    print("Verhältnis Schätzung ÷ gemessen im Band 0,5 bis 2:", all(0.5 <= e["verhaeltnis"] <= 2 for e in ergebnis.values()))


def main():
    if sys.argv[1:] == ["zeit"]:
        zeit_schaetzer()
        return
    auswahl = [k for k in NAMEN if not sys.argv[1:] or k in sys.argv[1:]]
    pfad = os.path.join(WURZEL, "daten", "tsg_voreinstellungen.json")
    ergebnis = {}
    if os.path.exists(pfad):
        with open(pfad, encoding="utf-8") as f:
            ergebnis = json.load(f)
    pruef = fehler = 0
    for kurz in auswahl:
        t0 = time.perf_counter()
        ok0, text0 = erwartung(kurz, NAMEN[kurz], STANDARD)
        z0 = time.perf_counter() - t0
        treffer, zeiten, abweichungen = 0, [], []
        for sd in MESS_SEEDS:
            t0 = time.perf_counter()
            ok, text = erwartung(kurz, NAMEN[kurz], sd)
            zeiten.append(time.perf_counter() - t0)
            treffer += ok
            if not ok and len(abweichungen) < 3:
                abweichungen.append(f"Zufalls-Seed {sd}: {text}")
        bestaetigt = ok0 and treffer >= 18
        pruef += 2
        fehler += (not ok0) + (treffer < 18)
        ergebnis[kurz] = {"name": NAMEN[kurz], "standard_9001": bool(ok0), "standard_text": text0, "mess_seeds_treffer": treffer, "mess_seeds": len(MESS_SEEDS),
                          "zeit_standard_s": round(z0, 2), "zeit_median_s": round(statistics.median(zeiten), 2), "zeit_max_s": round(max(zeiten), 2),
                          "bestaetigt": bool(bestaetigt), "abweichungen": abweichungen}
        print(f"{kurz} {NAMEN[kurz]}: 9001 {'ja' if ok0 else 'NEIN'}, Mess-Zufalls-Seeds {treffer}/20, Zeit Median {statistics.median(zeiten):.1f} s, max {max(zeiten):.1f} s", flush=True)
        print("   ", text0, flush=True)
        for a in abweichungen:
            print("    Abweichung:", a, flush=True)
    with open(pfad, "w", encoding="utf-8", newline="\n") as f:
        json.dump(ergebnis, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    print(f"GESAMT: {pruef} Prüfungen, {fehler} Fehler")


if __name__ == "__main__":
    main()
