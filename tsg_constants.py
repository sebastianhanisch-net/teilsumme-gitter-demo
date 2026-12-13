"""Konstanten: Regler-Grenzen, feste Annahmen, Farben und Voreinstellungen.

Rechenaufwand am Regler-Maximum (Python-LLL, Zeit gemessen in tsg_experimente.plane_gitterlauf geplant):
* Experiment 1: eine Instanz kostet beide Gitter (LLL über n+1 Zeilen mit großen Zahlen), rund O(n⁴ · b) in der Zahl der Vertauschungen; bei n = 40 und d = 0,3 etwa 0,4 s je Instanz.
  Darum begrenzt `plane_gitterlauf` Instanzzahl und Dichtepunkte auf eine Schätzung von höchstens GRENZE_GITTER_S.
* Experiment 4: Greedy und Karmarkar–Karp O(n log n) je Instanz; exakt (MITM) 2 · 2^(n/2) Summen je Instanz, daher nur bis N4_EXAKT_BIS.
* Experiment 5: n ≤ 20, je Instanz zwei Gitter und MITM mit 2^10 Summen."""

# Experiment 1: Wo kippt das Gitterverfahren? (live)
N1_MIN, N1_MAX, DEFAULT_N1 = 10, 40, 30
DICHTE_WAHL = (0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.25, 1.5)
DICHTEN_MIN, DICHTEN_MAX = 2, 4
DEFAULT_DICHTEN = (0.5, 0.8, 1.2)
M1_MIN, M1_MAX, DEFAULT_M1 = 8, 40, 20
DELTA_WAHL = (0.75, 0.9, 0.99)
DEFAULT_DELTA = 0.99
GRENZE_GITTER_S = 6.0          # Schätzung der Live-Rechenzeit je Klick (Cloud-Faktor nicht gemessen)
M1_MIN_GEPLANT = 8             # darunter wird die Instanzzahl nicht gesenkt

# Experiment 4: Zahlenpartition, Karmarkar–Karp gegen Greedy (live)
N4_MIN, N4_MAX, DEFAULT_N4 = 10, 160, 80
B4_MIN, B4_MAX, DEFAULT_B4 = 8, 40, 24
M4_MIN, M4_MAX, DEFAULT_M4 = 50, 300, 100
N4_EXAKT_BIS = 32              # darüber ist die exakte Suche (MITM) hier nicht mehr live

# Experiment 5: Falle „halbe Summe“ (live, nur n ≤ 20)
N5_MIN, N5_MAX, DEFAULT_N5 = 10, 20, 20
D5_WAHL = (0.5, 0.75, 1.0, 1.25, 1.5)
DEFAULT_D5 = 1.25
M5_MIN, M5_MAX, DEFAULT_M5 = 20, 120, 60

SEED_MAX, DEFAULT_SEED = 999999, 9001      # 9001 = Abstimm-Zufalls-Seed der Voreinstellungen; Mess-Zufalls-Seeds beginnen bei 100000

SCHWELLE_LO, SCHWELLE_CJLOSS = 0.6463, 0.9408   # Orakelschwellen aus der Literatur (nur Orientierung, im Grenzwert großer n)

COLOR_CJLOSS = "#2F6B65"
COLOR_LO = "#c0562c"
COLOR_GRAU = "rgba(120,120,120,0.8)"

V1, V2, V3 = "Das Gitter kippt (n = 30)", "Gegenfall d > 1 (n = 20)", "Leichter Bereich (n = 20)"
V4, V5, V6 = "Karmarkar–Karp gegen Greedy (n = 160)", "Gegenfall kleine Instanzen (n = 10)", "Falle: Gitter auf Partition (n = 20)"

_E4 = {"n4": DEFAULT_N4, "b4": DEFAULT_B4, "m4": DEFAULT_M4}
_E5 = {"n5": DEFAULT_N5, "d5": DEFAULT_D5, "m5": DEFAULT_M5}
_E1 = {"n1": DEFAULT_N1, "dichten": list(DEFAULT_DICHTEN), "m1": DEFAULT_M1, "delta": DEFAULT_DELTA}

PRESETS = {
    V1: {**_E1, **_E4, **_E5, "seed": DEFAULT_SEED},
    V2: {**_E1, "n1": 20, "dichten": [0.8, 1.25, 1.5], "m1": 40, **_E4, **_E5, "seed": DEFAULT_SEED},
    V3: {**_E1, "n1": 20, "dichten": [0.3, 0.4, 0.5], "m1": 20, **_E4, **_E5, "seed": DEFAULT_SEED},
    V4: {**_E1, **_E4, "n4": 160, "b4": 40, "m4": 100, **_E5, "seed": DEFAULT_SEED},
    V5: {**_E1, **_E4, "n4": 10, "b4": 16, "m4": 300, **_E5, "seed": DEFAULT_SEED},
    V6: {**_E1, **_E4, **_E5, "n5": 20, "d5": 1.5, "m5": 120, "seed": DEFAULT_SEED},
}
PRESET_HELP = {
    V1: "n = 30, Dichten 0,5 / 0,8 / 1,2, 20 Instanzen: LO kippt zwischen 0,5 und 0,8, CJLOSS zwischen 0,8 und 1,2, CJLOSS ist auf denselben Instanzen besser.",
    V2: "n = 20, Dichten 0,8 / 1,25 / 1,5, 40 Instanzen: oberhalb von d ≈ 1 findet CJLOSS meist irgendeine Lösung, die eingesetzte aber bei d = 1,25 nur in einem Teil der Fälle und bei d = 1,5 selten (Gegenfall).",
    V3: "n = 20, Dichten 0,3 / 0,4 / 0,5, 20 Instanzen: beide Gitter lösen alle Instanzen, kein Unterschied sichtbar.",
    V4: "n = 160, 40 Bit, 100 Instanzen: Karmarkar–Karp ist besser als Greedy.",
    V5: "n = 10, 16 Bit, 300 Instanzen: Karmarkar–Karp ist meist besser, in einigen Instanzen aber schlechter als Greedy (Gegenfall).",
    V6: "n = 20, d = 1,5, 120 Instanzen, Ziel halbe Summe: LO findet Lösungen, CJLOSS fast keine (die Rangfolge aus Experiment 1 gilt hier nicht).",
}
