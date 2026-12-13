"""Erzeuger der Teilsumme-Instanzen: n Zahlen gleichverteilt in 1 … 2^b − 1, dazu ein Ziel.

Dichte d = n / log₂(max a). Der Erzeuger setzt b = round(n / d); die tatsächliche Dichte (mit dem größten Wert) wird nachgerechnet.
**Zwei Ziele, nicht verwechseln:** „gepflanzt“ = Summe einer Teilmenge, in die jede Zahl mit Wahrscheinlichkeit 1/2 kommt (eine Lösung existiert immer);
„halb“ = ⌊Σ/2⌋ (Zahlenpartition: eine Lösung existiert nur manchmal). Zufall: SplitMix64 (tsg_rng.py), Zufalls-Seed je Instanz aus (Bereich, n, b, Nummer, Ziel)."""

import math
from dataclasses import dataclass

from tsg_rng import SplitMix64, mix_seed, rand_bits

ZIELE = ("gepflanzt", "halb")


@dataclass(frozen=True)
class Instanz:
    a: tuple
    s: int
    x: tuple | None        # gepflanzte Auswahl (0/1) oder None beim Ziel „halb“
    b: int
    ziel: str

    @property
    def n(self):
        return len(self.a)

    @property
    def dichte(self):
        return dichte(self.a)


def bits_fuer_dichte(n, d):
    """Bitzahl b = round(n / d), mindestens 2."""
    if d <= 0:
        raise ValueError("Dichte muss positiv sein")
    return max(2, int(round(n / d)))


def dichte(a):
    """Dichte n / log₂(max a); bei max a = 1 ist sie unbegrenzt."""
    m = max(a)
    return math.inf if m <= 1 else len(a) / math.log2(m)


def erzeuge(n, b, nummer, bereich, ziel="gepflanzt"):
    """Instanz Nummer `nummer` im Zufalls-Seed-Bereich `bereich` mit n Zahlen zu b Bit."""
    if ziel not in ZIELE:
        raise ValueError("ziel muss gepflanzt oder halb sein")
    if n < 1 or b < 1:
        raise ValueError("n und b müssen mindestens 1 sein")
    r = SplitMix64(mix_seed(bereich, n, b, nummer, 0 if ziel == "gepflanzt" else 1))
    a = tuple(rand_bits(r, b) for _ in range(n))
    if ziel == "gepflanzt":
        while True:
            x = tuple(1 if r.random() < 0.5 else 0 for _ in range(n))
            if any(x):
                break
        return Instanz(a, sum(ai for ai, xi in zip(a, x) if xi), x, b, ziel)
    return Instanz(a, sum(a) // 2, None, b, ziel)
