"""Eingefrorene Tabellen (daten/*.json, erzeugt von tools/tsg_make_tables.py) und ihre Auswertung für die Seite.

Alles, was teuer zu rechnen ist (Raster über n = 20 … 70 und die Dichte, κ-Raster, Zeitbänder), steht hier gefroren; die Seite rechnet es nie live.
Aufbereitete Größen (Kippstellen, Vergleiche, Sätze) kommen aus den Tabellen, damit keine Zahl im Text von Hand geschrieben ist."""

import json
import os
from functools import lru_cache

import tsg_verdikt as V

DATEN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "daten")
ARTEN = ("LO", "CJLOSS")


@lru_cache(maxsize=None)
def lade(name):
    with open(os.path.join(DATEN, name), encoding="utf-8") as f:
        return json.load(f)


def gitter():
    return lade("tsg_gitter.json")


def halb():
    return lade("tsg_halb.json")


def kappa():
    return lade("tsg_kappa.json")


def kk():
    return lade("tsg_kk.json")


def kosten():
    return lade("tsg_kosten.json")


def zeiten_fuer_schaetzer():
    """{(n, art): [(d, Sekunden), …]} aus den Mediansekunden der Gitterzellen (Band, nur zum Planen des Rechenbudgets)."""
    z = {}
    for c in gitter()["zellen"]:
        for art in ARTEN:
            if c[art]["zeit"] is not None:
                z.setdefault((c["n"], art), []).append((c["n"] / c["b"], c[art]["zeit"]))
    return {k: sorted(v) for k, v in z.items()}


def zellen_von(n):
    """Zellen des Rasters für n, nach Dichte aufsteigend."""
    return sorted((c for c in gitter()["zellen"] if c["n"] == n), key=lambda c: c["n"] / c["b"])


def ns_gitter():
    return sorted({c["n"] for c in gitter()["zellen"]})


def d50(n, art, ziel="eingesetzte"):
    """d50-Eintrag (Schätzwert, Median, p10, p90) oder None (im Raster nie unterschritten)."""
    for e in gitter()["d50"]:
        if e["n"] == n and e["art"] == art and e["ziel"] == ziel:
            return None if e["d50"] is None else (e["d50"], e["boot_median"], e["p10"], e["p90"])
    raise KeyError((n, art, ziel))


def d50_schritte(art):
    """Verdikt je benachbartem n (80-%-Bereiche der Bootstrap-Wiederholungen): [(n_klein, n_gross, Kategorie)]."""
    haupt = {int(k) for k in gitter()["meta"]["instanzen_haupt"]}
    ns = [n for n in ns_gitter() if n in haupt]       # Randzeilen (wenige Instanzen) bekommen kein Verdikt
    aus = []
    for a, b in zip(ns[:-1], ns[1:]):
        ea, eb = d50(a, art), d50(b, art)
        aus.append((a, b, V.verdikt_ueberlapp(None if ea is None else (ea[0], ea[2], ea[3]), None if eb is None else (eb[0], eb[2], eb[3]))))
    return aus


def paarvergleiche():
    """Gepaarter Vorzeichentest je Zelle (eingesetzte Lösung, CJLOSS gegen LO auf denselben Instanzen). Rückgabe Liste (n, b, Kategorie)."""
    aus = []
    for c in gitter()["zellen"]:
        v = V.verdikt_vergleich(c["nur_C"], c["nur_L"], c["CJLOSS"]["pl"], c["LO"]["pl"], c["m"])
        aus.append((c["n"], c["b"], c["d_soll"], v.kategorie))
    return aus


def kappa_schritte():
    """κ50 je n und der Schrittvergleich mit drei Schätzverfahren steht in `kappa()['schritte']`."""
    return kappa()["kappa50"]


def delta():
    return lade("tsg_delta.json")
