"""Gitter für die Teilsumme: Basis nach Lagarias/Odlyzko (LO) und nach Coster u. a. (CJLOSS), Auslesen einer Lösung aus der reduzierten Basis.

LO: Zeilen (eᵢ, N·aᵢ) und (0, N·s). CJLOSS (mit 2 skaliert, damit alles ganzzahlig bleibt): (2eᵢ, 2N·aᵢ) und (1,…,1, 2N·s). N = ⌊√n⌋ + 2.
Ein Erfolg ist **eine Zeile der reduzierten Basis, die durch Aufsummieren eine Teilmenge mit Summe s ergibt** (direkt nachgerechnet): „irgendeine
Lösung“; die **eingesetzte** Lösung ist genau die gepflanzte. Die Wahrheit liefert nie das Gitter, sondern tsg_exakt.py."""

import math
from dataclasses import dataclass

from tsg_lll import BasisAbhaengig, lll

ARTEN = ("LO", "CJLOSS")


def skalierung(n):
    """Gewicht N der letzten Spalte (⌊√n⌋ + 2)."""
    return math.isqrt(n) + 2


def gitter(a, s, art, N=None):
    """Zeilen der Gitterbasis (n + 1 Zeilen, n + 1 Spalten)."""
    n = len(a)
    if N is None:
        N = skalierung(n)
    zeilen = []
    if art == "LO":
        for i in range(n):
            v = [0] * (n + 1)
            v[i] = 1
            v[n] = N * a[i]
            zeilen.append(v)
        zeilen.append([0] * n + [N * s])
    elif art == "CJLOSS":
        for i in range(n):
            v = [0] * (n + 1)
            v[i] = 2
            v[n] = 2 * N * a[i]
            zeilen.append(v)
        zeilen.append([1] * n + [2 * N * s])
    else:
        raise ValueError("Art muss LO oder CJLOSS sein")
    return zeilen


def determinante_erwartet(a, s, art, N=None):
    """Determinante des Gitters nach der Rechnung: LO = N·s, CJLOSS = 2^n·N·|2s − Σa| (0: Basis linear abhängig)."""
    n = len(a)
    if N is None:
        N = skalierung(n)
    return N * s if art == "LO" else (2 ** n) * N * abs(2 * s - sum(a))


def anwendbar(a, s, art):
    """CJLOSS ist bei s = Σ/2 nicht anwendbar (die Basis ist dann linear abhängig); LO immer."""
    return art == "LO" or 2 * s != sum(a)


def lese_loesung(a, s, zeilen, art):
    """Sucht in den Zeilen der (reduzierten) Basis eine nichtleere Teilmenge mit Summe s. Rückgabe Liste 0/1 oder None."""
    n = len(a)
    for v in zeilen:
        if v[n] != 0:
            continue
        for vorzeichen in (1, -1):
            u = [vorzeichen * t for t in v[:n]]
            if art == "LO":
                if not all(t in (0, 1) for t in u):
                    continue
                x = u
            else:
                if not all(t in (1, -1) for t in u):
                    continue
                x = [(1 + t) // 2 for t in u]
            if any(x) and sum(ai * xi for ai, xi in zip(a, x)) == s:
                return x
    return None


@dataclass(frozen=True)
class GitterErgebnis:
    art: str
    anwendbar: bool          # False: CJLOSS bei Σ = 2s, nichts gerechnet
    erfolg: bool             # irgendeine Lösung in der reduzierten Basis
    loesung: tuple | None
    vertauschungen: int
    reduktionen: int


def loese(a, s, art, dnum=99, dden=100, N=None):
    """Baut das Gitter, reduziert es und liest eine Lösung aus. Zählt die Vertauschungen der LLL.

    Jede gefundene Teilmenge wird hier neu aufsummiert; eine falsche Summe wäre ein Fehler des Auslesens und löst AssertionError aus."""
    if not anwendbar(a, s, art):
        return GitterErgebnis(art, False, False, None, 0, 0)
    basis, tausch, kuerz = lll(gitter(a, s, art, N), dnum, dden)
    x = lese_loesung(a, s, basis, art)
    if x is not None:
        assert sum(ai * xi for ai, xi in zip(a, x)) == s and any(x), "gefundene Teilmenge summiert nicht zum Ziel"
    return GitterErgebnis(art, True, x is not None, None if x is None else tuple(x), tausch, kuerz)


__all__ = ["ARTEN", "BasisAbhaengig", "GitterErgebnis", "anwendbar", "determinante_erwartet", "gitter", "lese_loesung", "loese", "skalierung"]
