"""Rechenkerne der Experimente: eine Zelle = ein Reglerpunkt mit mehreren Instanzen. Live (App) und eingefroren (tools/tsg_make_tables.py) rechnen dieselben Funktionen.

Zählt wird je Zelle: wie oft das Gitter die **eingesetzte** (gepflanzte) bzw. **irgendeine** Lösung liefert, dazu die Wahrheit aus MITM (tsg_exakt.py).
Instanzen mit Σ = 2s werden für beide Gitter übersprungen und gezählt (CJLOSS ist dort nicht anwendbar), die nächste Nummer rückt nach."""

import math
import time
from statistics import median

import tsg_exakt as X
import tsg_gitter as G
import tsg_instanz as I
import tsg_partition as P
from tsg_rng import SplitMix64, mix_seed


def _eindeutig_zaehlbar(a):
    n = len(a)
    return n <= 30 or (n <= 40 and sum(a) < (1 << 62))


def gitter_zelle(n, d, m, bereich, arten=G.ARTEN, zaehle=False, zeit=False, dnum=99, dden=100):
    """m Instanzen mit Ziel „gepflanzt“ bei Dichte d (b = round(n/d)); beide Gitter auf denselben Instanzen.

    Rückgabe ein Wörterbuch (JSON-tauglich): d_soll, b, m, uebersprungen, je Art `pl` (eingesetzte), `irg` (irgendeine), dazu gepaart `nur_C`, `nur_L`
    (nur dieses Gitter findet die eingesetzte Lösung), `eindeutig` (Zahl der Instanzen mit genau einer Lösung, None ohne Zählung), Mediane von
    Vertauschungen, Größenreduktionen und LLL-Zeit."""
    b = I.bits_fuer_dichte(n, d)
    zelle = {"n": n, "d_soll": d, "b": b, "m": m, "uebersprungen": 0, "eindeutig": 0 if zaehle else None, "pruefungen": 0}
    for art in arten:
        zelle[art] = {"pl": 0, "irg": 0, "tausch": [], "kuerz": [], "zeit": []}
    nur = {"CJLOSS": 0, "LO": 0}
    fertig = 0
    nummer = -1
    while fertig < m:
        nummer += 1
        inst = I.erzeuge(n, b, nummer, bereich, "gepflanzt")
        if not G.anwendbar(inst.a, inst.s, "CJLOSS"):
            zelle["uebersprungen"] += 1
            continue
        fertig += 1
        if zaehle and _eindeutig_zaehlbar(inst.a):
            anzahl = X.zaehle_loesungen(list(inst.a), inst.s)
            assert anzahl >= 1, "MITM findet die eingesetzte Lösung nicht"
            zelle["pruefungen"] += 1
            zelle["eindeutig"] += anzahl == 1
        else:
            anzahl = None
        eingesetzt = {}
        for art in arten:
            t0 = time.perf_counter()
            r = G.loese(list(inst.a), inst.s, art, dnum, dden)
            dt = time.perf_counter() - t0
            gefunden = r.erfolg
            pl = gefunden and r.loesung == inst.x
            eingesetzt[art] = pl
            if gefunden and anzahl is not None:
                assert anzahl >= 1, "Gitter findet eine Lösung, MITM zählt 0"
                zelle["pruefungen"] += 1
            zelle[art]["irg"] += gefunden
            zelle[art]["pl"] += pl
            zelle[art]["tausch"].append(r.vertauschungen)
            zelle[art]["kuerz"].append(r.reduktionen)
            if zeit:
                zelle[art]["zeit"].append(dt)
        if len(arten) == 2:
            nur["CJLOSS"] += eingesetzt["CJLOSS"] and not eingesetzt["LO"]
            nur["LO"] += eingesetzt["LO"] and not eingesetzt["CJLOSS"]
    for art in arten:
        z = zelle[art]
        z["tausch"] = median(z["tausch"])
        z["kuerz"] = median(z["kuerz"])
        z["zeit"] = median(z["zeit"]) if z["zeit"] else None
    zelle["nur_C"], zelle["nur_L"] = nur["CJLOSS"], nur["LO"]
    return zelle


def gitter_lauf(n, dichten, m, bereich, **kw):
    """Eine Zelle je Dichte (aufsteigend gerechnet in der Reihenfolge von `dichten`)."""
    return [gitter_zelle(n, d, m, bereich, **kw) for d in dichten]


def kk_zelle(n, b, m, bereich, exakt=False):
    """Karmarkar–Karp gegen Greedy auf m Instanzen mit Ziel „halb“ (Zahlen in 1 … 2^b − 1).

    Rückgabe: besser/gleich/schlechter (KK gegen Greedy je Instanz, kleinerer Unterschied gewinnt), Mediane, Median der Verhältnisse KK ÷ max(Greedy, 1)
    je Instanz; mit `exakt` (Summe < 2^62) zusätzlich perfekt (Optimum 0 bzw. 1) und KK = Optimum."""
    besser = gleich = schlechter = perf_kk = perf_gr = perf_ex = kk_ist_ex = 0
    gr, kk, ex, verh = [], [], [], []
    for nummer in range(m):
        inst = I.erzeuge(n, b, nummer, bereich, "halb")
        a = list(inst.a)
        g, k = P.greedy_diff(a), P.kk_diff(a)
        par = sum(a) % 2
        assert g % 2 == par and k % 2 == par, "Parität des Unterschieds"
        besser += k < g
        gleich += k == g
        schlechter += k > g
        perf_kk += k == par
        perf_gr += g == par
        gr.append(g)
        kk.append(k)
        verh.append(k / max(g, 1))
        if exakt:
            e = X.exakt_diff_mitm(a)
            assert e <= k and e <= g and e % 2 == par, "exakt ist nie schlechter und hat dieselbe Parität"
            ex.append(e)
            perf_ex += e == par
            kk_ist_ex += k == e
    z = {"n": n, "b": b, "m": m, "besser": besser, "gleich": gleich, "schlechter": schlechter, "perfekt_kk": perf_kk, "perfekt_greedy": perf_gr,
         "median_greedy": median(gr), "median_kk": median(kk), "median_verhaeltnis": median(verh)}
    if exakt:
        z.update({"perfekt_exakt": perf_ex, "kk_gleich_exakt": kk_ist_ex, "median_exakt": median(ex),
                  "median_kk_durch_exakt": median(k / max(e, 1) for k, e in zip(kk, ex))})
    return z


def perfekt_zelle(n, b, m, bereich):
    """Anteil der Instanzen (Ziel „halb“) mit perfekter Zweiteilung, exakt per MITM; wo die Summe klein ist, zusätzlich per Bitset-DP geprüft."""
    perfekt = pruefungen = 0
    for nummer in range(m):
        inst = I.erzeuge(n, b, nummer, bereich, "halb")
        a = list(inst.a)
        e = X.exakt_diff_mitm(a)
        if sum(a) <= 2 * 10 ** 7:
            assert e == X.exakt_diff_dp(a), "MITM und Bitset-DP unterscheiden sich"
            pruefungen += 1
        perfekt += P.perfekt(e, a)
        assert e <= P.kk_diff(a) and e <= P.greedy_diff(a)
    return {"n": n, "b": b, "m": m, "kappa": b / n, "perfekt": perfekt, "pruefungen": pruefungen}


def halb_zelle(n, d, m, bereich):
    """Ziel „halbe Summe“ bei Dichte d: LO auf allen Instanzen, CJLOSS nur bei ungerader Summe (sonst Basis linear abhängig).

    Rückgabe die Zähler getrennt nach ungerader und gerader Summe; `nur_C`/`nur_L` gepaart auf den Instanzen mit ungerader Summe."""
    b = I.bits_fuer_dichte(n, d)
    z = {"n": n, "d_soll": d, "b": b, "m": m, "ung": 0, "ger": 0, "ex_ung": 0, "ex_ger": 0, "lo_ung": 0, "lo_ger": 0, "cj_ung": 0, "nur_C": 0, "nur_L": 0}
    for nummer in range(m):
        inst = I.erzeuge(n, b, nummer, bereich, "halb")
        a = list(inst.a)
        existiert = X.zaehle_loesungen(a, inst.s) >= 1
        lo = G.loese(a, inst.s, "LO").erfolg
        assert not (lo and not existiert), "LO findet eine Lösung, die es nicht gibt"
        if G.anwendbar(a, inst.s, "CJLOSS"):
            z["ung"] += 1
            z["ex_ung"] += existiert
            z["lo_ung"] += lo
            cj = G.loese(a, inst.s, "CJLOSS").erfolg
            assert not (cj and not existiert), "CJLOSS findet eine Lösung, die es nicht gibt"
            z["cj_ung"] += cj
            z["nur_C"] += cj and not lo
            z["nur_L"] += lo and not cj
        else:
            z["ger"] += 1
            z["ex_ger"] += existiert
            z["lo_ger"] += lo
    return z


# ---------------------------------------------------------------------------------------------------- d50 und κ50 (Schätzer, Bootstrap)
def schnitt_von_links(xs, anteile, grenze=0.5):
    """Erste Unterschreitung von `grenze` von links (lineare Interpolation); xs[0], wenn schon der erste Punkt darunter liegt; None, wenn nie."""
    if anteile[0] < grenze:
        return xs[0]
    for i in range(1, len(xs)):
        if anteile[i] < grenze <= anteile[i - 1]:
            f = (anteile[i - 1] - grenze) / (anteile[i - 1] - anteile[i])
            return xs[i - 1] + f * (xs[i] - xs[i - 1])
    return None


def schnitt_von_oben(xs, anteile, grenze=0.5):
    """Wie `schnitt_von_links`, aber bei fallender Kurve gegen x (κ): erste Stelle, an der der Anteil von oben kommend unter die Grenze fällt (Punkt 0 darf nicht darunter liegen)."""
    for i in range(1, len(xs)):
        if anteile[i] < grenze <= anteile[i - 1]:
            f = (anteile[i - 1] - grenze) / (anteile[i - 1] - anteile[i])
            return xs[i - 1] + f * (xs[i] - xs[i - 1])
    return None


def binomial_ziehen(r, m, p):
    """Anzahl der Erfolge in m Versuchen mit Wahrscheinlichkeit p (SplitMix64, plattformfest)."""
    return sum(1 for _ in range(m) if r.random() < p)


def bootstrap_schnitt(xs, erfolge, m_je_punkt, wiederholungen, zufalls_seed, schnitt=schnitt_von_links):
    """Bootstrap über Instanzen: je Punkt Binomial(m, beobachteter Anteil) (gleich dem Ziehen mit Zurücklegen aus 0/1-Werten).

    Rückgabe (Median, p10, p90, Zahl der Wiederholungen ohne Schnitt). Die Bereiche p10 bis p90 sind der 80-%-Bereich."""
    r = SplitMix64(zufalls_seed)
    werte = []
    nie = 0
    for _ in range(wiederholungen):
        anteile = [binomial_ziehen(r, m, k / m) / m for k, m in zip(erfolge, m_je_punkt)]
        v = schnitt(xs, anteile)
        if v is None:
            nie += 1
        else:
            werte.append(v)
    if not werte:
        return None, None, None, nie
    werte.sort()
    return quantil(werte, 0.5), quantil(werte, 0.1), quantil(werte, 0.9), nie


def quantil(sortiert, q):
    """Quantil mit linearer Interpolation (wie numpy.percentile, Methode „linear“) einer sortierten Liste."""
    pos = q * (len(sortiert) - 1)
    lo = int(pos)
    hi = min(lo + 1, len(sortiert) - 1)
    return sortiert[lo] + (pos - lo) * (sortiert[hi] - sortiert[lo])


def d50_mit_bootstrap(dichten, erfolge, m_je_punkt, zufalls_seed, wiederholungen=400):
    """d50 = erste Unterschreitung von 0,5 von links; (Schätzwert, Median, p10, p90, nie) oder None, wenn im Raster nie unterschritten."""
    est = schnitt_von_links(dichten, [k / m for k, m in zip(erfolge, m_je_punkt)])
    if est is None:
        return None
    med, lo, hi, nie = bootstrap_schnitt(dichten, erfolge, m_je_punkt, wiederholungen, zufalls_seed)
    return est, med, lo, hi, nie


def _logit(p):
    p = min(max(p, 1e-3), 1 - 1e-3)
    return math.log(p / (1 - p))


def k50_logit(xs, anteile):
    """κ50 mit linearer Interpolation in logit(Anteil) gegen κ (zweites Schätzverfahren)."""
    for i in range(1, len(xs)):
        if anteile[i] < 0.5 <= anteile[i - 1]:
            la, lb = _logit(anteile[i - 1]), _logit(anteile[i])
            return xs[i - 1] + la / (la - lb) * (xs[i] - xs[i - 1])
    return None


def _expit(z):
    if z >= 0:
        return 1 / (1 + math.exp(-z))
    e = math.exp(z)
    return e / (1 + e)


def _softplus(z):
    return max(z, 0.0) + math.log1p(math.exp(-abs(z)))


def _loglik(pts, m, b0, b1):
    return sum(-k * _softplus(-(b0 * x + b1)) - (m - k) * _softplus(b0 * x + b1) for x, k in pts)


def k50_fit(xs, erfolge, m):
    """κ50 aus der logistischen Anpassung logit(P) = β0·κ + β1 (Maximum Likelihood, Newton-Verfahren mit Schrittteilung, Startwert aus der Regression der Logits;
    Punkte mit Anteil in (0,02; 0,98)); None ohne Fit oder bei steigender Kurve."""
    pts = [(x, k) for x, k in zip(xs, erfolge) if 0.02 < k / m < 0.98]
    if len(pts) < 3:
        return None
    mx = sum(x for x, _ in pts) / len(pts)
    ys = [_logit(k / m) for _, k in pts]
    my = sum(ys) / len(ys)
    var = sum((x - mx) ** 2 for x, _ in pts)
    if var == 0:
        return None
    b0 = sum((x - mx) * (y - my) for (x, _), y in zip(pts, ys)) / var
    b1 = my - b0 * mx
    for _ in range(100):
        g0 = g1 = h00 = h01 = h11 = 0.0
        for x, k in pts:
            p = _expit(b0 * x + b1)
            w = m * p * (1 - p)
            g0 += x * (k - m * p)
            g1 += k - m * p
            h00 += w * x * x
            h01 += w * x
            h11 += w
        det = h00 * h11 - h01 * h01
        if det <= 0:
            return None
        s0 = (h11 * g0 - h01 * g1) / det
        s1 = (-h01 * g0 + h00 * g1) / det
        alt = _loglik(pts, m, b0, b1)
        t = 1.0
        while t > 1e-6 and _loglik(pts, m, b0 + t * s0, b1 + t * s1) < alt - 1e-12:
            t /= 2
        b0 += t * s0
        b1 += t * s1
        if max(abs(t * s0), abs(t * s1)) < 1e-10:
            break
    return None if b0 >= 0 else -b1 / b0


KAPPA_VERFAHREN = {"L": lambda xs, ks, m: schnitt_von_oben(xs, [k / m for k in ks]),
                   "G": lambda xs, ks, m: k50_logit(xs, [k / m for k in ks]),
                   "F": lambda xs, ks, m: k50_fit(xs, ks, m)}


def kappa_schritte(raster, wiederholungen, zufalls_seed):
    """κ50 je n mit drei Schätzverfahren und parametrischem Bootstrap; Unterschied zwischen benachbarten n nur, wenn bei ALLEN drei Verfahren der 80-%-Bereich
    (p10 bis p90) der Differenz auf derselben Seite von 0 liegt (Regel vorab, tsg_verdikt.verdikt_kappa_schritt).

    `raster` = {n: (kappas, perfekt_je_punkt, m)}. Rückgabe {"schaetzung": {n: {verfahren: κ50}}, "schritte": [{von, nach, bereiche, kategorie}]}."""
    from tsg_verdikt import verdikt_kappa_schritt

    ns = sorted(raster)
    r = SplitMix64(zufalls_seed)
    est = {n: {v: f(raster[n][0], raster[n][1], raster[n][2]) for v, f in KAPPA_VERFAHREN.items()} for n in ns}
    draws = {n: {v: [] for v in KAPPA_VERFAHREN} for n in ns}
    for n in ns:
        xs, ks, m = raster[n]
        for _ in range(wiederholungen):
            kb = [binomial_ziehen(r, m, k / m) for k in ks]
            for v, f in KAPPA_VERFAHREN.items():
                w = f(xs, kb, m)
                draws[n][v].append(float("nan") if w is None else w)
    schritte = []
    for a, b in zip(ns[:-1], ns[1:]):
        bereiche, diffs = {}, {}
        for v in KAPPA_VERFAHREN:
            d = sorted(y - x for x, y in zip(draws[a][v], draws[b][v]) if x == x and y == y)  # NaN (Fit ohne Ergebnis) fällt heraus
            bereiche[v] = (quantil(d, 0.1), quantil(d, 0.9)) if d else (float("nan"), float("nan"))      # ohne Wiederholung: kein Unterschied belegbar
            diffs[v] = None if est[a][v] is None or est[b][v] is None else est[b][v] - est[a][v]
        schritte.append({"von": a, "nach": b, "differenz": diffs, "bereiche": bereiche, "kategorie": verdikt_kappa_schritt(list(bereiche.values()))})
    return {"schaetzung": est, "schritte": schritte}


# ---------------------------------------------------------------------------------------------------- Rechenbudget von Experiment 1
def seed_bootstrap(*teile):
    return mix_seed(100500, *teile)


def schaetze_sekunden(zeiten, n, dichten, m, arten=("LO", "CJLOSS")):
    """Zeitschätzung für m Instanzen je Dichte aus den eingefrorenen Mediansekunden.

    `zeiten[(n, art)]` = Liste (d, Sekunden), aufsteigend in d, für die gemessenen n. Zwischen den Dichten log-log-interpoliert, zwischen zwei gemessenen n
    linear in n; außerhalb des gemessenen Bereichs wird die nächste Reihe benutzt."""
    ns = sorted({k[0] for k in zeiten})

    def interp(punkte, d):
        xs = [math.log(p[0]) for p in punkte]
        ys = [math.log(max(p[1], 1e-9)) for p in punkte]
        x = math.log(d)
        if x <= xs[0]:
            return math.exp(ys[0])
        if x >= xs[-1]:
            return math.exp(ys[-1])
        for i in range(1, len(xs)):
            if x <= xs[i]:
                f = (x - xs[i - 1]) / (xs[i] - xs[i - 1])
                return math.exp(ys[i - 1] + f * (ys[i] - ys[i - 1]))
        return math.exp(ys[-1])

    def reihe(nn, d):
        return sum(interp(sorted(zeiten[(nn, art)]), d) for art in arten)

    lo = max([x for x in ns if x <= n], default=ns[0])
    hi = min([x for x in ns if x >= n], default=ns[-1])
    gesamt = 0.0
    for d in dichten:
        if lo == hi:
            t = reihe(lo, d)
        else:
            f = (n - lo) / (hi - lo)
            t = (1 - f) * reihe(lo, d) + f * reihe(hi, d)
        gesamt += m * t
    return gesamt


def plane_gitterlauf(zeiten, n, dichten, m, grenze_s=6.0, m_min=8, max_punkte_n40=2):
    """Rechenbudget von Experiment 1: Instanzzahl und Dichtepunkte so verkleinern, dass die Schätzung unter `grenze_s` bleibt.

    Regeln: erst die Instanzzahl bis m_min senken; bei n ≥ 40 höchstens `max_punkte_n40` Dichtepunkte (die kleinsten); reicht das nicht, weitere
    Punkte von oben streichen, nie unter zwei Punkte. Rückgabe (Dichten, Instanzzahl, Schätzung in s, geändert: bool)."""
    dichten = sorted(dichten)
    geaendert = False
    if n >= 40 and len(dichten) > max_punkte_n40:
        dichten = dichten[:max_punkte_n40]
        geaendert = True
    m_neu = m
    while True:
        est = schaetze_sekunden(zeiten, n, dichten, m_neu)
        if est <= grenze_s:
            break
        if m_neu > m_min:
            m_neu = max(m_min, int(m_neu * grenze_s / est))
            geaendert = True
            if schaetze_sekunden(zeiten, n, dichten, m_neu) > grenze_s and m_neu > m_min:
                m_neu = max(m_min, m_neu - 1)
            continue
        if len(dichten) > 2:
            dichten = dichten[:-1]
            geaendert = True
            continue
        break
    return dichten, m_neu, schaetze_sekunden(zeiten, n, dichten, m_neu), geaendert or m_neu != m
