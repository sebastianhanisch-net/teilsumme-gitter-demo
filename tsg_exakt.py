"""Exakte Verfahren für Teilsumme und Zahlenpartition: Meet-in-the-middle (MITM), Bitset-DP, Aufzählung.

Sie liefern die Wahrheit, gegen die jedes Gitterergebnis gemessen wird: „eine Lösung existiert“, „wie viele Lösungen“, „kleinster Unterschied“.
Das Gitter selbst (tsg_gitter.py) wird nie als Wahrheit benutzt. Jede Funktion ist eine Einheit mit eigener Mini-Instanz in den Tests."""

import numpy as np

INT64_GRENZE = 1 << 62  # darunter rechnet MITM in int64, darüber mit Python-Ganzzahlen (Dtype object)


def _teilsummen(zahlen, gross):
    """Alle 2^len(zahlen) Teilsummen als Feld (int64 oder object)."""
    arr = np.zeros(1, dtype=object if gross else np.int64)
    for v in zahlen:
        arr = np.concatenate([arr, arr + (v if gross else np.int64(v))])
    return arr


def zaehle_loesungen(a, s):
    """Anzahl der Teilmengen von `a` mit Summe `s` (Meet-in-the-middle: zwei Hälften, sortieren, Paare per Suche zählen).

    Die leere Menge zählt mit, wenn s = 0 ist. Kosten: zweimal 2^(n/2) Summen."""
    n = len(a)
    h = n // 2
    gross = sum(a) >= INT64_GRENZE or s >= INT64_GRENZE
    s1, s2 = _teilsummen(a[:h], gross), _teilsummen(a[h:], gross)
    s2.sort()
    if gross:
        t = np.array([s - u for u in s1], dtype=object)
    else:
        t = np.int64(s) - s1
    lo = np.searchsorted(s2, t, side="left")
    hi = np.searchsorted(s2, t, side="right")
    return int((hi - lo).sum())


def mitm_summen(n):
    """Zahl der Teilsummen, die MITM bei n Zahlen bildet (beide Hälften zusammen)."""
    h = n // 2
    return (1 << h) + (1 << (n - h))


def dp_erreichbar(a, ziel_max):
    """Bitset-DP: Bit k der Rückgabe ist gesetzt, wenn k (≤ ziel_max) als Teilsumme von `a` erreichbar ist."""
    maske = (1 << (ziel_max + 1)) - 1
    reach = 1
    for v in a:
        reach |= (reach << v) & maske
    return reach


def dp_zellen(n, ziel):
    """Zellen der Tabelle n·(Ziel+1) des Rucksack-DP (Zähleinheit des Vergleichs; das Bitset fasst viele Zellen in ein Wort)."""
    return n * (ziel + 1)


def zaehle_dp(a, s):
    """Anzahl der Teilmengen mit Summe s per Zählungs-DP (zweites Verfahren gegen MITM); Tabelle der Länge s + 1."""
    w = [0] * (s + 1)
    w[0] = 1
    for v in a:
        for k in range(s, v - 1, -1):
            w[k] += w[k - v]
    return w[s]


def zaehle_aufzaehlung(a, s):
    """Anzahl der Teilmengen mit Summe s durch Aufzählung aller 2^n Teilmengen (nur kleine n; Orakel)."""
    summen = [0]
    for v in a:
        summen = summen + [u + v for u in summen]
    return sum(1 for u in summen if u == s)


def exakt_diff_mitm(zahlen):
    """Kleinster Unterschied |Σ_A − Σ_B| über alle Zweiteilungen (exakt, MITM). Voraussetzung: Summe < 2^62."""
    gesamt = sum(zahlen)
    if gesamt >= INT64_GRENZE:
        raise ValueError("Summe zu groß für int64")
    if not zahlen:
        return 0
    h = len(zahlen) // 2
    s1, s2 = _teilsummen(zahlen[:h], False), _teilsummen(zahlen[h:], False)
    s2.sort()
    ziel = np.int64(gesamt // 2) - s1  # gesucht: s2 möglichst groß mit s1 + s2 <= Σ/2
    pos = np.searchsorted(s2, ziel, side="right") - 1
    ok = pos >= 0
    best = np.where(ok, s1 + s2[np.clip(pos, 0, None)], -1)
    return int(gesamt - 2 * best.max())


def exakt_diff_dp(zahlen):
    """Kleinster Unterschied per Bitset-DP (zweites Verfahren; nur für kleine Summen)."""
    gesamt = sum(zahlen)
    reach = dp_erreichbar(zahlen, gesamt // 2)
    return gesamt - 2 * (reach.bit_length() - 1)


def exakt_diff_aufzaehlung(zahlen):
    """Kleinster Unterschied durch Aufzählung aller 2^(n−1) Vorzeichenmuster (Orakel, n ≤ 20)."""
    if not zahlen:
        return 0
    summen = [zahlen[0]]
    for x in zahlen[1:]:
        summen = [u + x for u in summen] + [u - x for u in summen]
    return min(abs(u) for u in summen)
