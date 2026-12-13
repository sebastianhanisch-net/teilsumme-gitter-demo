"""LLL-Basisreduktion (Lenstra, Lenstra, Lovász), ganzzahlig nach Cohen, Algorithmus 2.6.7, mit Zählern.

Eigene Fassung: nur ganze Zahlen (die Gram-Schmidt-Größen d_i und λ_ij bleiben ganz), Parameter δ = dnum/dden. Zähleinheit sind die
**Vertauschungen** benachbarter Zeilen; die **Größenreduktionen** werden daneben gezählt. Bei |μ| = 1/2 wird nicht gekürzt (strikte Regel);
die reduzierte Basis ist deshalb nicht eindeutig, und „das Verfahren scheitert“ gilt für diese Fassung, nicht für die Instanz."""


class BasisAbhaengig(ValueError):
    """Die Zeilen sind linear abhängig; LLL ist dafür nicht anwendbar (Gram-Determinante 0)."""


def skalarprodukt(u, v):
    s = 0
    for p, q in zip(u, v):
        s += p * q
    return s


def lll(basis, dnum=99, dden=100):
    """Reduziert die Zeilen von `basis` (Liste ganzzahliger Listen, linear unabhängig). Rückgabe (Basis, Vertauschungen, Größenreduktionen).

    δ muss in (1/4, 1] liegen. Linear abhängige Zeilen lösen `BasisAbhaengig` aus (statt einer Division durch null)."""
    if not (4 * dnum > dden and dnum <= dden):
        raise ValueError("δ muss in (1/4, 1] liegen")
    b = [list(v) for v in basis]
    n = len(b)
    if n == 0:
        return b, 0, 0
    d = [0] * (n + 1)
    d[0] = 1
    lam = [[0] * n for _ in range(n)]
    d[1] = skalarprodukt(b[0], b[0])
    if d[1] == 0:
        raise BasisAbhaengig("Nullzeile")
    k, kmax = 1, 0
    tausch = kuerz = 0

    def reduziere(k, l):
        nonlocal kuerz
        t = 2 * lam[k][l]
        if abs(t) > d[l + 1]:
            q = (t + d[l + 1]) // (2 * d[l + 1])
            bk, bl = b[k], b[l]
            for i in range(len(bk)):
                bk[i] -= q * bl[i]
            lam[k][l] -= q * d[l + 1]
            lk, ll = lam[k], lam[l]
            for i in range(l):
                lk[i] -= q * ll[i]
            kuerz += 1

    while k < n:
        if k > kmax:
            kmax = k
            for j in range(k + 1):
                u = skalarprodukt(b[k], b[j])
                for i in range(j):
                    u = (d[i + 1] * u - lam[k][i] * lam[j][i]) // d[i]
                if j < k:
                    lam[k][j] = u
                else:
                    if u == 0:
                        raise BasisAbhaengig("Zeile %d hängt von den vorigen ab" % k)
                    d[k + 1] = u
        reduziere(k, k - 1)
        if dden * (d[k + 1] * d[k - 1] + lam[k][k - 1] ** 2) < dnum * d[k] ** 2:
            tausch += 1
            b[k], b[k - 1] = b[k - 1], b[k]
            for j in range(k - 1):
                lam[k][j], lam[k - 1][j] = lam[k - 1][j], lam[k][j]
            lm = lam[k][k - 1]
            bn = (d[k - 1] * d[k + 1] + lm * lm) // d[k]
            for i in range(k + 1, kmax + 1):
                t = lam[i][k]
                lam[i][k] = (d[k + 1] * lam[i][k - 1] - lm * t) // d[k]
                lam[i][k - 1] = (bn * t + lm * lam[i][k]) // d[k + 1]
            d[k] = bn
            k = max(1, k - 1)
        else:
            for l in range(k - 2, -1, -1):
                reduziere(k, l)
            k += 1
    return b, tausch, kuerz
