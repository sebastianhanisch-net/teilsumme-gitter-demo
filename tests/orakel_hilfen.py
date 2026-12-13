"""Unabhängige Vergleichsverfahren für die Tests (nicht Teil der App): LLL in exakten Brüchen (zwei Fassungen), Gram–Schmidt, Determinanten, Aufzählungen.

Alles hier rechnet auf einem anderen Weg als die Module der Demo (kein Import aus tsg_*): Brüche statt der ganzzahligen d_i und λ_ij von Cohen,
Gram–Schmidt in jedem Schritt von vorn, Aufzählung aller Teilmengen statt MITM oder DP."""

import itertools
import math
from fractions import Fraction


def gram_schmidt(zeilen):
    n = len(zeilen)
    bs, mu = [], [[Fraction(0)] * n for _ in range(n)]
    for i in range(n):
        v = [Fraction(t) for t in zeilen[i]]
        for j in range(i):
            mu[i][j] = sum(Fraction(p) * q for p, q in zip(zeilen[i], bs[j])) / sum(q * q for q in bs[j])
            v = [p - mu[i][j] * q for p, q in zip(v, bs[j])]
        bs.append(v)
    return mu, [sum(q * q for q in v) for v in bs]


def lll_bruch(basis, delta):
    """Zweite Fassung: dieselbe Regel (erst b_k gegen b_{k−1} kürzen, dann Lovász, sonst vertauschen, sonst die übrigen kürzen; bei |μ| = 1/2 nicht kürzen),
    aber in exakten Brüchen mit Gram–Schmidt von vorn in jedem Schritt. Rückgabe (Basis, Vertauschungen, Größenreduktionen)."""
    b = [list(v) for v in basis]
    n = len(b)
    tausch = kuerz = 0

    def kuerze(k, l):
        nonlocal kuerz
        mu, _ = gram_schmidt(b)
        if abs(mu[k][l]) > Fraction(1, 2):
            q = math.floor(mu[k][l] + Fraction(1, 2))
            b[k] = [p - q * r for p, r in zip(b[k], b[l])]
            kuerz += 1

    k = 1
    while k < n:
        kuerze(k, k - 1)
        mu, nq = gram_schmidt(b)
        if nq[k] < (delta - mu[k][k - 1] ** 2) * nq[k - 1]:
            b[k], b[k - 1] = b[k - 1], b[k]
            tausch += 1
            k = max(1, k - 1)
        else:
            for l in range(k - 2, -1, -1):
                kuerze(k, l)
            k += 1
    return b, tausch, kuerz


def lll_lehrbuch(basis, delta, rundung):
    """Lehrbuch-Fassung in Brüchen: b_k gegen alle b_j (j = k−1 … 0) kürzen, dann Lovász; Rundung 'oben' = floor(μ + 1/2), 'gerade' = Python-round."""
    b = [list(v) for v in basis]
    n = len(b)
    k = 1
    while k < n:
        for j in range(k - 1, -1, -1):
            mu, _ = gram_schmidt(b)
            m = mu[k][j]
            q = math.floor(m + Fraction(1, 2)) if rundung == "oben" else round(m)
            if q != 0:
                b[k] = [p - q * r for p, r in zip(b[k], b[j])]
        mu, nq = gram_schmidt(b)
        if nq[k] >= (delta - mu[k][k - 1] ** 2) * nq[k - 1]:
            k += 1
        else:
            b[k], b[k - 1] = b[k - 1], b[k]
            k = max(k - 1, 1)
    return b


def ist_reduziert(zeilen, delta):
    """Größenreduktion (|μ| ≤ 1/2) und Lovász-Bedingung nach der Definition."""
    mu, nq = gram_schmidt(zeilen)
    n = len(zeilen)
    groess = all(abs(mu[i][j]) <= Fraction(1, 2) for i in range(n) for j in range(i))
    lovasz = all(nq[k] >= (delta - mu[k][k - 1] ** 2) * nq[k - 1] for k in range(1, n))
    return groess, lovasz


def gram_det(zeilen):
    _, nq = gram_schmidt(zeilen)
    d = Fraction(1)
    for q in nq:
        d *= q
    return d


def det_bruch(zeilen):
    """Determinante per Gauß-Elimination in Brüchen (0 bei linear abhängigen Zeilen)."""
    m = [[Fraction(t) for t in r] for r in zeilen]
    n = len(m)
    d = Fraction(1)
    for c in range(n):
        p = next((r for r in range(c, n) if m[r][c] != 0), None)
        if p is None:
            return Fraction(0)
        if p != c:
            m[c], m[p] = m[p], m[c]
            d = -d
        d *= m[c][c]
        for r in range(c + 1, n):
            f = m[r][c] / m[c][c]
            m[r] = [t - f * u for t, u in zip(m[r], m[c])]
    return d


def umrechnung_ganz_det1(alt, neu):
    """Gleiches Gitter? T mit neu = T·alt muss ganzzahlig sein und Determinante ±1 haben (Gauß–Jordan in Brüchen). Rückgabe (ganz, Determinante von T)."""
    n = len(alt)
    m = [[Fraction(alt[i][j]) for j in range(n)] + [Fraction(int(i == k)) for k in range(n)] for i in range(n)]
    for c in range(n):
        p = next(r for r in range(c, n) if m[r][c] != 0)
        m[c], m[p] = m[p], m[c]
        piv = m[c][c]
        m[c] = [t / piv for t in m[c]]
        for r in range(n):
            if r != c and m[r][c] != 0:
                f = m[r][c]
                m[r] = [t - f * u for t, u in zip(m[r], m[c])]
    inv = [row[n:] for row in m]
    t = [[sum(Fraction(neu[i][k]) * inv[k][j] for k in range(n)) for j in range(n)] for i in range(n)]
    return all(x.denominator == 1 for row in t for x in row), det_bruch(t)


def teilmengen_mit_summe(zahlen, ziel):
    """Alle Teilmengen (als Bitmaske) mit der Summe `ziel`, durch Aufzählung."""
    return [m for m in range(1 << len(zahlen)) if sum(z for i, z in enumerate(zahlen) if m >> i & 1) == ziel]


def kleinster_unterschied(zahlen):
    """Kleinster |Σ_A − Σ_B| über alle 2^(n−1) Zweiteilungen (erste Zahl immer in A)."""
    if not zahlen:
        return 0
    best = None
    for m in range(1 << (len(zahlen) - 1)):
        sa = zahlen[0] + sum(z for i, z in enumerate(zahlen[1:]) if m >> i & 1)
        df = abs(sum(zahlen) - 2 * sa)
        if best is None or df < best:
            best = df
    return best


def anteil_perfekt(n, b):
    """Alle (2^b − 1)^n Zahlenfolgen durchzählen: Anteil mit perfekter Aufteilung (Unterschied 0 bzw. 1), per Bitset-Erreichbarkeit. Rückgabe (Anteil, perfekt, gesamt)."""
    werte = range(1, 1 << b)
    ok = gesamt = 0
    for z in itertools.product(werte, repeat=n):
        gesamt += 1
        tot = sum(z)
        reach = 1
        for v in z:
            reach |= reach << v
        best = (reach & ((1 << (tot // 2 + 1)) - 1)).bit_length() - 1  # größte erreichbare Teilsumme ≤ Σ/2
        ok += (tot - 2 * best) <= 1
    return Fraction(ok, gesamt), ok, gesamt


def anteil_perfekt_vorzeichen(n, b):
    """Zweiter Weg: Unterschied per Vorzeichenaufzählung (nur kleine n, b)."""
    ok = 0
    for z in itertools.product(range(1, 1 << b), repeat=n):
        ok += min(abs(sum(s * x for s, x in zip((1,) + sg, z))) for sg in itertools.product((1, -1), repeat=n - 1)) <= 1
    return ok
