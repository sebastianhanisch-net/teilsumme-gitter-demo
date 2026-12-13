"""Verdikte der Seite als reine Funktionen, mit den Regeln vor dem Lauf festgelegt (jede Funktion ist gegen alle Fälle getestet).

Rauschregeln: Anteile mit 80-%-Wilson-Bereich (z = 1,2816); gepaarte Vergleiche mit zweiseitigem exaktem Vorzeichentest, Schwelle p < 0,05
(nur Instanzen, in denen genau eines der beiden Verfahren gelingt); ohne Schwelle heißt es „kein Unterschied erkennbar“, bei lauter Gleichständen
„beide gleich“. Jede Funktion gibt `Verdikt(art, kategorie, text)` zurück: `art` ist der Name des Streamlit-Elements (success, info, warning),
`kategorie` das maschinenlesbare Urteil (die Tests und Voreinstellungen prüfen dieses), `text` der Satz der Seite."""

import math
from typing import NamedTuple

Z80 = 1.2816          # 80-%-Bereich (p10 bis p90)
P_SCHWELLE = 0.05


class Verdikt(NamedTuple):
    art: str
    kategorie: str
    text: str


def _z(x, stellen):
    """Zahl mit Dezimalkomma (Texte der Seite)."""
    return f"{x:.{stellen}f}".replace(".", ",")


def _d(x):
    """Dichte mit zwei Stellen und Dezimalkomma (die Bitzahl ist ganz, die Dichte n/b daher nur ungefähr der gewünschte Wert)."""
    return _z(x, 2)


def wilson(k, m, z=Z80):
    """Wilson-Bereich zu k Erfolgen in m Versuchen (bei m = 0: der ganze Bereich 0 bis 1)."""
    if m == 0:
        return (0.0, 1.0)
    p = k / m
    nenner = 1 + z * z / m
    mitte = (p + z * z / (2 * m)) / nenner
    halb = z * math.sqrt(p * (1 - p) / m + z * z / (4 * m * m)) / nenner
    return (max(0.0, mitte - halb), min(1.0, mitte + halb))


def vorzeichen_p(b, c):
    """Zweiseitiger exakter Vorzeichentest (Binomial 1/2) über b + c Instanzen, in denen genau eines der beiden Verfahren gelingt."""
    k = b + c
    if k == 0:
        return 1.0
    return min(1.0, 2 * sum(math.comb(k, i) for i in range(min(b, c) + 1)) / 2 ** k)


def wo_kippt(dichten, erfolge, m):
    """Index der ersten Dichte, deren Quote unter 0,5 liegt (None: nie), Text, „unsicher“ (Wilson-Bereich um 0,5), Dichte des Wiederanstiegs."""
    q = [k / m for k in erfolge]
    idx = next((i for i, v in enumerate(q) if v < 0.5), None)
    if idx is None:
        return None, f"kippt im gewählten Bereich (bis d = {_d(dichten[-1])}) nicht (kleinste Quote {_z(min(q), 2)})", False, None
    wieder = next((dichten[j] for j in range(idx + 1, len(dichten)) if q[j] >= 0.5), None)
    if idx == 0:
        text = f"liegt schon bei d = {_d(dichten[0])} unter 0,5 ({erfolge[0]} von {m})"
        punkte = [0]
    else:
        text = f"kippt zwischen d = {_d(dichten[idx - 1])} ({erfolge[idx - 1]} von {m}) und d = {_d(dichten[idx])} ({erfolge[idx]} von {m})"
        punkte = [idx - 1, idx]
    unsicher = any(wilson(erfolge[i], m)[0] <= 0.5 <= wilson(erfolge[i], m)[1] for i in punkte)
    if unsicher:
        text += "; bei dieser Instanzzahl nicht sicher unter oder über 0,5"
    if wieder is not None:
        text += f"; steigt bei d = {_d(wieder)} wieder auf mindestens 0,5 (nicht glatt)"
    return idx, text, unsicher, wieder


def verdikt_vergleich(nur_c, nur_l, k_c, k_l, m_gesamt):
    """Gepaarter Vergleich CJLOSS gegen LO über alle Dichtepunkte: nur_c = nur CJLOSS findet die eingesetzte Lösung, nur_l = nur LO."""
    p = vorzeichen_p(nur_c, nur_l)
    if nur_c == 0 and nur_l == 0:
        if k_c == k_l == m_gesamt:
            return Verdikt("info", "beide lösen alle", "Beide Gitter lösen alle Instanzen: kein Unterschied sichtbar.")
        if k_c == k_l == 0:
            return Verdikt("info", "beide scheitern", "Beide Gitter scheitern an allen Instanzen: kein Unterschied sichtbar.")
        return Verdikt("info", "gleich", "Beide Gitter haben auf jeder Instanz dasselbe Ergebnis (nur CJLOSS 0, nur LO 0).")
    zus = f"nur CJLOSS {nur_c}, nur LO {nur_l}, p = {_z(p, 3)}"
    if nur_c > nur_l and p < P_SCHWELLE:
        return Verdikt("success", "CJLOSS besser", f"CJLOSS besser als LO auf denselben Instanzen ({zus}).")
    if nur_l > nur_c and p < P_SCHWELLE:
        return Verdikt("warning", "LO besser", f"LO besser als CJLOSS auf denselben Instanzen ({zus}).")
    return Verdikt("info", "kein Unterschied erkennbar", f"Kein Unterschied erkennbar ({zus}; bei dieser Instanzzahl nicht entscheidbar).")


def verdikt_gitter(dichten, k_c, k_l, nur_c, nur_l, m):
    """Experiment 1: Kippstelle je Gitter (nach der eingesetzten Lösung) und gepaarter Vergleich.

    Rückgabe {"cjloss": (Index, Text, unsicher, Wiederanstieg), "lo": (...), "vergleich": Verdikt}."""
    return {
        "cjloss": wo_kippt(dichten, k_c, m),
        "lo": wo_kippt(dichten, k_l, m),
        "vergleich": verdikt_vergleich(nur_c, nur_l, sum(k_c), sum(k_l), m * len(dichten)),
    }


def verdikt_gegenfall(dichten, k_irgendeine, k_eingesetzte, m):
    """Gegenfall oberhalb von d ≈ 1: je Dichte „nichts gefunden“, „gleich“, „Gegenfall sichtbar“ oder „Lücke im Rauschen“.

    „Gegenfall sichtbar“: Untergrenze der „irgendeine“-Quote über 0,5 und Obergrenze der „eingesetzte“-Quote unter 0,5 (80-%-Wilson-Bereiche)."""
    aus = []
    for ka, kp in zip(k_irgendeine, k_eingesetzte):
        if kp > ka:
            raise ValueError("die eingesetzte Lösung kann nicht öfter gefunden werden als irgendeine")
        if ka == 0:
            aus.append("nichts gefunden")
        elif ka == kp:
            aus.append("gleich")
        elif wilson(ka, m)[0] > 0.5 and wilson(kp, m)[1] < 0.5:
            aus.append("Gegenfall sichtbar")
        else:
            aus.append("Lücke im Rauschen")
    return aus


def verdikt_kk(besser, gleich, schlechter, n_instanzen):
    """Karmarkar–Karp gegen Greedy je Instanz (kleinerer Unterschied gewinnt), Vorzeichentest; Gegenfälle werden mit Zähler genannt."""
    if besser + gleich + schlechter != n_instanzen:
        raise ValueError("die Zähler müssen zur Instanzzahl summieren")
    p = vorzeichen_p(besser, schlechter)
    zus = f" (KK besser in {besser}, gleich in {gleich}, schlechter in {schlechter} von {n_instanzen}; Vorzeichentest p = {_z(p, 3)})"
    if besser == 0 and schlechter == 0:
        return Verdikt("info", "gleich", "KK und Greedy liefern auf jeder Instanz denselben Unterschied" + zus)
    if besser > schlechter and p < P_SCHWELLE:
        gegen = f" Gegenfall: KK ist in {schlechter} Instanzen schlechter als Greedy." if schlechter else ""
        return Verdikt("success", "KK besser", "KK besser als Greedy" + zus + "." + gegen)
    if schlechter > besser and p < P_SCHWELLE:
        return Verdikt("warning", "Greedy besser", "Greedy besser als KK" + zus + ".")
    return Verdikt("info", "kein Unterschied erkennbar", "Kein Unterschied erkennbar" + zus + ".")


def verdikt_halb(m_ungerade, m_gerade, existiert_ungerade, k_c, k_l, nur_c, nur_l):
    """Experiment 5 (Ziel = halbe Summe, nur Instanzen mit ungerader Summe, dort ist CJLOSS anwendbar): gepaart LO gegen CJLOSS."""
    if m_ungerade == 0:
        return Verdikt("info", "nicht anwendbar", f"CJLOSS nicht anwendbar: alle {m_gerade} Summen sind gerade (die Basis ist dann linear abhängig, Determinante 0).")
    if existiert_ungerade == 0:
        return Verdikt("info", "nichts zu finden", f"Unter den {m_ungerade} Instanzen mit ungerader Summe gibt es keine perfekte Aufteilung: nichts zu finden.")
    zus = (f"auf denselben {m_ungerade} Instanzen mit ungerader Summe (eine Lösung existiert in {existiert_ungerade}); "
           f"die {m_gerade} Instanzen mit gerader Summe sind für CJLOSS nicht gemessen")
    if k_c == 0 and k_l == 0:
        return Verdikt("info", "beide finden nichts", "Beide Gitter finden nichts " + zus + ".")
    p = vorzeichen_p(nur_c, nur_l)
    if nur_l > nur_c and p < P_SCHWELLE:
        return Verdikt("warning", "LO besser", f"LO besser: LO findet {k_l}, CJLOSS {k_c} {zus} (p = {_z(p, 3)}).")
    if nur_c > nur_l and p < P_SCHWELLE:
        return Verdikt("success", "CJLOSS besser", f"CJLOSS besser: CJLOSS findet {k_c}, LO {k_l} {zus} (p = {_z(p, 3)}).")
    return Verdikt("info", "kein Unterschied erkennbar", f"Kein Unterschied erkennbar: LO findet {k_l}, CJLOSS {k_c} {zus} (p = {_z(p, 3)}).")


def verdikt_ueberlapp(a, b):
    """Vergleich zweier d50 mit 80-%-Bereichen: a, b = (Schätzwert, p10, p90) oder None (im Raster nie unterschritten). Rückgabe die Kategorie."""
    if a is None or b is None:
        return "kein d50 im Raster"
    if a[1] > b[2]:
        return "fällt"
    if b[1] > a[2]:
        return "steigt"
    return "nicht unterscheidbar"


def verdikt_kappa_schritt(bereiche):
    """κ50 zwischen zwei n: `bereiche` = je Schätzverfahren (p10, p90) der Differenz κ50(größeres n) − κ50(kleineres n).

    Ein Unterschied wird nur genannt, wenn bei ALLEN Verfahren der Bereich auf derselben Seite von 0 liegt."""
    seiten = [1 if lo > 0 else (-1 if hi < 0 else 0) for lo, hi in bereiche]
    if seiten and all(s == 1 for s in seiten):
        return "steigt"
    if seiten and all(s == -1 for s in seiten):
        return "fällt"
    return "nicht unterscheidbar"
