"""Zahlenpartition: Greedy, Karmarkar–Karp (Differenzenmethode) und der Unterschied zum exakten Optimum.

Unterschied = |Σ_A − Σ_B| bei einer Zweiteilung der Zahlen. „Perfekt“ heißt Unterschied 0 (gerade Summe) bzw. 1 (ungerade Summe)."""

import heapq


def greedy_ablauf(zahlen):
    """Absteigend sortiert, jede Zahl in die leichtere Menge (Gleichstand: Menge A). Rückgabe (Unterschied, Schritte (Zahl, Menge, Σ_A, Σ_B))."""
    s1 = s2 = 0
    schritte = []
    for x in sorted(zahlen, reverse=True):
        if s1 <= s2:
            s1 += x
            schritte.append((x, "A", s1, s2))
        else:
            s2 += x
            schritte.append((x, "B", s1, s2))
    return abs(s1 - s2), schritte


def greedy_diff(zahlen):
    """Unterschied der Greedy-Zweiteilung."""
    return greedy_ablauf(zahlen)[0]


def kk_diff(zahlen):
    """Differenzenmethode von Karmarkar und Karp: die zwei größten Zahlen durch ihre Differenz ersetzen, bis eine Zahl bleibt; sie ist der Unterschied."""
    if not zahlen:
        return 0
    h = [-x for x in zahlen]
    heapq.heapify(h)
    while len(h) > 1:
        x = -heapq.heappop(h)
        y = -heapq.heappop(h)
        heapq.heappush(h, -(x - y))
    return -h[0]


def kk_ablauf(zahlen):
    """Wie `kk_diff`, aber mit Rückverfolgung. Rückgabe (Unterschied, Folge der Differenzbildungen (x, y, x − y), Seite A, Seite B als Indexmengen)."""
    h = [(-x, i, ({i}, set())) for i, x in enumerate(zahlen)]
    heapq.heapify(h)
    folge = []
    zaehler = len(zahlen)
    while len(h) > 1:
        x, _, (pa, pb) = heapq.heappop(h)
        y, _, (qa, qb) = heapq.heappop(h)
        x, y = -x, -y
        folge.append((x, y, x - y))
        heapq.heappush(h, (-(x - y), zaehler, (pa | qb, pb | qa)))  # die kleinere Zahl kommt auf die Gegenseite
        zaehler += 1
    d, _, (sa, sb) = h[0]
    return -d, folge, sa, sb


def perfekt(unterschied, zahlen):
    """Eine Zweiteilung ist perfekt, wenn ihr Unterschied nur noch von der Parität der Summe abhängt (0 bei gerader, 1 bei ungerader Summe)."""
    return unterschied == sum(zahlen) % 2


def kappa(b, n):
    """κ = b / n: Bitzahl der Zahlen je Zahl."""
    return b / n
