"""Texte der Seite. Jede Zahl, die eine Messung nennt, kommt aus den eingefrorenen Tabellen (tsg_tabellen.py) oder aus dem Live-Lauf, nie von Hand.

Verdikte (Sätze mit „besser“, „fällt“, „kippt“) kommen aus tsg_verdikt.py; hier stehen nur Rahmen, Beschriftungen und die Zusammenfassungen über Tabellen."""

import tsg_constants as C
import tsg_tabellen as T
import tsg_verdikt as V


# ------------------------------------------------------------------------------------------------ Zahlen
def zahl(x, stellen=2):
    """Dezimalzahl mit Komma."""
    return f"{x:.{stellen}f}".replace(".", ",")


def gross(x):
    """Ganze Zahl mit Punkt als Tausendertrenner; große oder sehr kleine Zahlen in Exponentenschreibweise (4,155e9)."""
    if x == 0:
        return "0"
    if abs(x) >= 1e6 or abs(x) < 1e-3:
        m, e = f"{x:.3e}".split("e")
        return m.replace(".", ",") + "e" + str(int(e))
    if float(x).is_integer() or abs(x) >= 10:                 # Mediane gerader Stichproben sind halbzahlig: auf ganze Zahlen runden
        return f"{int(round(x)):,}".replace(",", ".")
    return zahl(x, 3)


def bereich(t):
    """(Schätzwert, Median, p10, p90) → „0,887 [0,875; 0,918]“ (Median der Bootstrap-Wiederholungen mit 80-%-Bereich)."""
    return "kein d50 im Raster" if t is None else f"{zahl(t[1], 3)} [{zahl(t[2], 3)}; {zahl(t[3], 3)}]"


def haupt_ns():
    meta = T.gitter()["meta"]["instanzen_haupt"]
    return sorted(int(k) for k in meta)


def rand_ns():
    return [n for n in T.ns_gitter() if n not in haupt_ns()]


# ------------------------------------------------------------------------------------------------ Kopf
def einleitung():
    return ("**Teilsumme** heißt: Aus n Zahlen soll eine Auswahl genau ein vorgegebenes Ziel ergeben. Ein **Gitterverfahren** (LLL-Reduktion) kann das für „dünn liegende“ Zahlen lösen; wie dünn, hängt von n ab, und bei dichteren Zahlen "
            "findet es die eingesetzte Lösung mit wachsender Dichte seltener. Hier lässt sich messen, wo es kippt, was es kostet und was passiert, wenn man dasselbe Verfahren auf die **Zahlenpartition** (zwei gleich schwere Hälften) loslässt, "
            "bei der Karmarkar–Karp (Differenzverfahren) ohne Gitter den Unterschied schon bei großen n weit unter den des Greedy-Verfahrens drückt (nicht unbedingt auf 0).")


def kernbotschaft():
    """Kernbotschaft: die Zahlen und Richtungen aus den Tabellen; der Satz „sinkt“ erscheint nur, wenn die Schrittverdikte es tragen."""
    ns = haupt_ns()
    a, b = ns[0], ns[-1]
    cj_a, cj_b, lo_a, lo_b = T.d50(a, "CJLOSS"), T.d50(b, "CJLOSS"), T.d50(a, "LO"), T.d50(b, "LO")
    teile = ["**Teilsumme:** Aus n Zahlen soll eine Auswahl genau das Ziel ergeben. Ein Gitterverfahren (LLL, eigene Fassung, δ = 0,99) findet die dafür **eingesetzte** Auswahl "
             "nur, solange die Zahlen dünn liegen (Dichte d = n ÷ Bitzahl der größten Zahl)."]
    if cj_a and cj_b and lo_a and lo_b:
        alle_fallen = all(k == "fällt" for art in ("CJLOSS", "LO") for _, _, k in T.d50_schritte(art))
        schritt = ("Der Punkt, an dem es nur noch jede zweite eingesetzte Auswahl wiederfindet (d50), sinkt mit n (in jedem Schritt des Rasters n = " + ", ".join(str(n) for n in ns) + ")"
                   if alle_fallen else "Der Punkt, an dem es nur noch jede zweite eingesetzte Auswahl wiederfindet (d50), liegt bei größerem n tiefer, doch nicht in jedem Schritt unterscheidbar")
        teile.append(f"{schritt}: beim besseren Gitter (CJLOSS) von d = {zahl(cj_a[1])} bei n = {a} auf {zahl(cj_b[1])} bei n = {b}, "
                     f"beim einfacheren (LO) von {zahl(lo_a[1])} auf {zahl(lo_b[1])} (Zufallsinstanzen, {min(c['m'] for c in T.gitter()['zellen'] if c['n'] in ns)} bis "
                     f"{max(c['m'] for c in T.gitter()['zellen'] if c['n'] in ns)} je Zelle).")
    teile.append(f"Die Schwellen {zahl(C.SCHWELLE_LO, 4)} und {zahl(C.SCHWELLE_CJLOSS, 4)} der Literatur gelten im Grenzwert großer n und mit einem Löser für kürzeste Gittervektoren; "
                 f"bei n ≤ {ns[-1]} sind sie nur Orientierung.")
    return " ".join(teile)


def so_funktioniert():
    return (
        "**Aufgabe.** n Zahlen aᵢ, gleichverteilt in 1 … 2ᵇ − 1, und ein Ziel s: Gibt es eine Auswahl, deren Summe s ist? **Dichte** d = n ÷ log₂(größte Zahl); der Generator setzt b = round(n ÷ d). "
        "Es gibt zwei Ziele, die man nicht verwechseln darf: **„gepflanzt“** (Experimente 1 bis 3): eine zufällige Auswahl wird eingesetzt, ihre Summe ist s, eine Lösung existiert also immer; "
        "**„halbe Summe“** (Experimente 4 und 5): s = ⌊Σ ÷ 2⌋, das ist die Zahlenpartition, eine perfekte Aufteilung gibt es nur manchmal.\n\n"
        "**Gitter.** Aus den Zahlen entsteht eine Basis aus n + 1 Vektoren. LLL macht sie kürzer und kürzer; steht in der reduzierten Basis ein Vektor mit lauter 0 und 1 (bzw. ±1), "
        "ergibt das Aufsummieren der zugehörigen Zahlen das Ziel. **LO** (Lagarias/Odlyzko) und **CJLOSS** (Coster u. a., das zweite Gitter mit einer Zeile aus lauter Einsen) "
        "unterscheiden sich nur in dieser Basis. „Erfolg“ heißt hier: eine Zeile der reduzierten Basis ergibt das Ziel (**irgendeine** Lösung); die **eingesetzte** Lösung ist genau die gepflanzte. "
        "Soweit nichts anderes steht, meinen Quoten und d50 die eingesetzte Lösung. Die Wahrheit (existiert eine Lösung, wie viele) kommt nie aus dem Gitter, sondern aus einer exakten Suche "
        "(Meet-in-the-middle, Bitset-DP, Aufzählung).\n\n"
        "**Partition.** Der Unterschied zweier Hälften soll klein werden. **Greedy** legt jede Zahl (größte zuerst) auf die leichtere Seite; **Karmarkar–Karp** (KK, Differenzbildung) ersetzt "
        "die zwei größten Zahlen durch ihre Differenz; **exakt** rechnet hier Meet-in-the-middle. „Perfekt“ heißt Unterschied 0 (bei ungerader Summe 1); κ = b ÷ n."
    )


def handbeispiel_text():
    return (
        "**Handbeispiel (ausgesucht, nicht typisch).** Die Zahlen 31, 26, 72, 111, 17, 51, 127, 226 mit dem Ziel 524: Es gibt genau eine Lösung (31 + 72 + 17 + 51 + 127 + 226, Summe 661, "
        "Dichte 1,0230, 228 verschiedene Teilsummen). Mit der eigenen LLL (δ = 0,99) scheitert LO nach 45 Vertauschungen und 82 Größenreduktionen, CJLOSS gelingt nach 51 und 86 "
        "(mit δ = 3/4: LO 28 und 63 gescheitert, CJLOSS 34 und 69 gelungen). „LO scheitert“ gilt für diese LLL-Fassung, nicht für die Instanz: bei Gleichstand |μ| = 1/2 ist die reduzierte Basis "
        "nicht eindeutig. Die Zahlen prüft `tests/test_handbeispiel.py`.\n\n"
        "**Partition:** 31, 24, 20, 16, 14, 10, 8, 7, 4 (Summe 134): Greedy lässt den Unterschied 4, Karmarkar–Karp 2, die beste Aufteilung 0."
    )


# ------------------------------------------------------------------------------------------------ Experiment 1
def gitter_unterschrift(s, a1):
    return (f"Live gerechnet: n = {s.n1}, Zufalls-Seed {s.seed}, δ = {zahl(s.delta)}, {a1.m} Instanzen je Dichte, Ziel „gepflanzt“. "
            "Quoten für die eingesetzte Lösung; „irgendeine“ zählt jede Lösung. Beide Gitter rechnen auf denselben Instanzen.")


def budget_hinweis(s, a1):
    alt = ", ".join(zahl(d) for d in a1.angefragt)
    neu = ", ".join(zahl(d) for d in a1.dichten)
    return (f"Das Rechenbudget (geschätzt höchstens {zahl(C.GRENZE_GITTER_S, 0)} s je Klick) hat die Auswahl verkleinert: Dichten {neu} statt {alt}, "
            f"{a1.m} statt {a1.m_angefragt} Instanzen je Dichte. Kleinere Instanzzahl heißt gröbere Quoten (das Urteil darunter berücksichtigt das).")


def gitter_tabelle(a1):
    zeilen = []
    for z in a1.zellen:
        zeilen.append({
            "Dichte d (n ÷ Bitzahl)": zahl(z["n"] / z["b"]), "Bitzahl b": z["b"],
            "CJLOSS eingesetzte": f"{z['CJLOSS']['pl']} von {a1.m}", "CJLOSS irgendeine": f"{z['CJLOSS']['irg']} von {a1.m}",
            "LO eingesetzte": f"{z['LO']['pl']} von {a1.m}", "LO irgendeine": f"{z['LO']['irg']} von {a1.m}",
            "nur CJLOSS": z["nur_C"], "nur LO": z["nur_L"],
            "genau eine Lösung": f"{z['eindeutig']} von {a1.m}" if z["eindeutig"] is not None else "nicht gezählt",
            "übersprungen (Σ = 2s)": z["uebersprungen"],
        })
    return zeilen


def gegenfall_saetze(a1):
    aus = []
    for z, kat in zip(a1.zellen, a1.gegenfall):
        d = z["n"] / z["b"]
        if d <= 1.0 or kat in ("nichts gefunden", "gleich"):
            continue
        if kat == "Gegenfall sichtbar":
            aus.append(f"Gegenfall bei d = {zahl(d)}: CJLOSS findet in {z['CJLOSS']['irg']} von {a1.m} Instanzen irgendeine Lösung, aber nur in {z['CJLOSS']['pl']} die eingesetzte. "
                       "Oberhalb von d ≈ 1 kann es mehrere Lösungen geben (Deutung; die Spalte „genau eine Lösung“ zählt es bei n ≤ 30), „Erfolg“ ist dort nicht die eingesetzte Lösung.")
        else:
            aus.append(f"Bei d = {zahl(d)} liegt der Abstand zwischen „irgendeine“ ({z['CJLOSS']['irg']} von {a1.m}) und „eingesetzte“ ({z['CJLOSS']['pl']}) im Rauschen: bei dieser Instanzzahl nicht entscheidbar.")
    return aus


# ------------------------------------------------------------------------------------------------ Experiment 2
def e2_unterschrift(tab):
    meta = tab["meta"]
    ms = {n: next(c["m"] for c in tab["zellen"] if c["n"] == n) for n in T.ns_gitter()}
    haupt = ", ".join(f"n = {n}: {ms[n]}" for n in haupt_ns())
    rand = ", ".join(f"n = {n}: {ms[n]}" for n in rand_ns())
    return (f"Gefroren (erzeugt mit tools/tsg_make_tables.py; {meta['pruefungen']} Prüfungen gegen die exakte Suche). Instanzen je Zelle: {haupt}"
            + (f"; Randzeilen {rand} mit weniger Dichtepunkten" if rand else "")
            + f". d50 = erste Unterschreitung der Quote 0,5 (eingesetzte Lösung) von links, linear interpoliert; Angabe Median [p10; p90] von {meta['bootstrap']} Bootstrap-Wiederholungen (80-%-Bereich). "
            f"Gestrichelt: die Orakelschwellen der Literatur ({zahl(C.SCHWELLE_LO, 4)} und {zahl(C.SCHWELLE_CJLOSS, 4)}), die im Grenzwert großer n und mit einem Löser für kürzeste Gittervektoren gelten.")


def d50_tabelle():
    zeilen = []
    for n in T.ns_gitter():
        m = next(c["m"] for c in T.zellen_von(n))
        punkte = len(T.zellen_von(n))
        zeilen.append({"n": n, "Instanzen je Zelle": m, "Dichtepunkte": punkte, "LO d50": bereich(T.d50(n, "LO")), "CJLOSS d50": bereich(T.d50(n, "CJLOSS")),
                       "Zeile": "Randbefund (wenige Instanzen), ohne Urteil" if n in rand_ns() else "Hauptraster"})
    return zeilen


def d50_urteile():
    aus = []
    ns = haupt_ns()
    for art in ("CJLOSS", "LO"):
        schritte = T.d50_schritte(art)
        kat = {(a, b): k for a, b, k in schritte}
        if all(k == "fällt" for k in kat.values()):
            aus.append(f"{art}: d50 fällt in jedem Schritt von n = {ns[0]} bis n = {ns[-1]} ({', '.join(f'{a} → {b}' for a, b in kat)}): die 80-%-Bereiche benachbarter n überlappen nirgends.")
        else:
            teile = "; ".join(f"{a} → {b}: {k}" for (a, b), k in kat.items())
            aus.append(f"{art}: Schritte von n zu n (Bereiche überlappen nicht = fällt/steigt): {teile}.")
    if rand_ns():
        e = []
        for n in rand_ns():
            m = next(c["m"] for c in T.zellen_von(n))
            e.append(f"n = {n} ({m} Instanzen): CJLOSS {bereich(T.d50(n, 'CJLOSS'))}, LO {bereich(T.d50(n, 'LO'))}")
        aus.append("Randzeilen ohne Urteil (der Bootstrap-Bereich zeigt die kleine Instanzzahl nicht): " + "; ".join(e) + ".")
    return aus


def zellen_unterschrift(n):
    z = T.zellen_von(n)
    return f"{z[0]['m']} Instanzen je Dichte, δ = 0,99"


def paar_urteil():
    haupt = set(haupt_ns())
    kategorien = [k for n, _, _, k in T.paarvergleiche() if n in haupt]
    zaehl = {k: kategorien.count(k) for k in set(kategorien)}
    gleich = sum(zaehl.get(k, 0) for k in ("beide lösen alle", "beide scheitern", "gleich"))
    text = (f"Gepaart auf denselben Instanzen (Vorzeichentest je Zelle, p < 0,05) in {len(kategorien)} Zellen (n = {min(haupt)} bis {max(haupt)} × Dichten): "
            f"CJLOSS besser in {zaehl.get('CJLOSS besser', 0)}, LO besser in {zaehl.get('LO besser', 0)}, kein Unterschied erkennbar in {zaehl.get('kein Unterschied erkennbar', 0)}, "
            f"beide gleich in {gleich}. Das gilt für das Ziel „gepflanzt“; beim Ziel „halbe Summe“ (Experiment 5) nicht.")
    return text


# ------------------------------------------------------------------------------------------------ Experiment 3
def e3_unterschrift():
    return ("Gefroren. Zeiten sind Bänder (Python-LLL gegen numpy-Meet-in-the-middle, belasteter Rechner, wenige Läufe) und gehören nicht zu den Aussagen; "
            "die Zähler (Vertauschungen, Summen, Zellen) sind exakt. DP-Zellen = n · (s + 1) mit dem mittleren Ziel s.")


def kosten_tabelle():
    k = T.kosten()
    zeilen = []
    for r in k["lll_d05"]:
        zeilen.append({"Verfahren": "LLL (CJLOSS), d = 0,5", "n": r["n"], "Bitzahl b": r["b"], "Läufe": r["m"], "Zeit Median": f"{zahl(r['median'], 3)} s",
                       "Zähler": f"{gross(r['tausch_median'])} Vertauschungen", "findet eingesetzte": f"{r['erfolg_eingesetzte']} von {r['m']}"})
    for r in k["mitm_d08"]:
        zeilen.append({"Verfahren": "Meet-in-the-middle, d = 0,8", "n": r["n"], "Bitzahl b": r["b"], "Läufe": r["m"], "Zeit Median": f"{zahl(r['median'], 3)} s",
                       "Zähler": f"{gross(r['summen'])} Summen; DP {gross(r['dp_zellen'])} Zellen", "findet eingesetzte": f"{r['gefunden']} von {r['m']} (exakt)"})
    for r in k["lll_d08"]:
        zeilen.append({"Verfahren": "LLL (CJLOSS), d = 0,8", "n": r["n"], "Bitzahl b": r["b"], "Läufe": r["m"], "Zeit Median": f"{zahl(r['median'], 3)} s",
                       "Zähler": "", "findet eingesetzte": f"{r['erfolg_eingesetzte']} von {r['m']}"})
    return zeilen


def kosten_urteile():
    k = T.kosten()
    aus = []
    l8 = {r["n"]: r for r in k["lll_d08"]}
    m8 = {r["n"]: r for r in k["mitm_d08"]}
    gemeinsam = sorted(set(l8) & set(m8))
    if gemeinsam:
        n = 40 if 40 in gemeinsam else gemeinsam[-1]
        zelle = min(T.zellen_von(n), key=lambda c: abs(c["n"] / c["b"] - 0.8))
        schneller = "schneller" if l8[n]["median"] < m8[n]["median"] else "nicht schneller"
        aus.append(f"Bei d ≈ 0,8 und n = {n} ist LLL in diesem Lauf {schneller} als Meet-in-the-middle ({zahl(l8[n]['median'], 3)} s gegen {zahl(m8[n]['median'], 3)} s, Bänder, "
                   f"{l8[n]['m']} Läufe), findet die eingesetzte Lösung aber nicht verlässlich: im Raster (Experiment 2) findet CJLOSS bei n = {n}, d = {zahl(zelle['n'] / zelle['b'])} "
                   f"sie in {zelle['CJLOSS']['pl']} von {zelle['m']} Instanzen (Messwert dieser Stichprobe, andere Stichproben streuen), Meet-in-the-middle als exakte Suche in allen Läufen ({m8[n]['gefunden']} von {m8[n]['m']}). Zeit gegen Zuverlässigkeit.")
    n_max = max(r["n"] for r in k["lll_d05"])
    aus.append(f"LLL im leichten Bereich (d = 0,5) wächst bis n = {n_max} auf {zahl(max(r['median'] for r in k['lll_d05']), 2)} s (Median, Band); die Zahl der Vertauschungen ist der gerätunabhängige Zähler.")
    return aus


# ------------------------------------------------------------------------------------------------ Experiment 4
def kk_unterschrift(s, a4):
    z = a4.zelle
    return (f"Live gerechnet: n = {s.n4}, Zahlen in 1 … 2^{s.b4} − 1 (κ = {zahl(s.b4 / s.n4)}), {s.m4} Instanzen, Zufalls-Seed {s.seed}, Ziel „halbe Summe“. "
            + ("Exakt (Meet-in-the-middle) mitgerechnet." if a4.exakt else f"Exakt nicht live: die exakte Suche läuft hier nur bis n = {C.N4_EXAKT_BIS}.")
            + f" Vergleich je Instanz: der kleinere Unterschied gewinnt ({z['m']} Instanzen).")


def kk_tabelle(a4):
    z = a4.zelle
    zeilen = [
        {"Verfahren": "Greedy", "Median des Unterschieds": gross(z["median_greedy"]), "perfekt (Unterschied 0 oder 1)": f"{z['perfekt_greedy']} von {z['m']}"},
        {"Verfahren": "Karmarkar–Karp", "Median des Unterschieds": gross(z["median_kk"]), "perfekt (Unterschied 0 oder 1)": f"{z['perfekt_kk']} von {z['m']}"},
    ]
    if a4.exakt:
        zeilen.append({"Verfahren": "exakt", "Median des Unterschieds": gross(z["median_exakt"]), "perfekt (Unterschied 0 oder 1)": f"{z['perfekt_exakt']} von {z['m']}"})
        zeilen.append({"Verfahren": "KK gleich dem Optimum", "Median des Unterschieds": "", "perfekt (Unterschied 0 oder 1)": f"{z['kk_gleich_exakt']} von {z['m']}"})
    zeilen.append({"Verfahren": "Median KK ÷ Greedy je Instanz (Nenner mindestens 1)", "Median des Unterschieds": gross(z["median_verhaeltnis"]), "perfekt (Unterschied 0 oder 1)": ""})
    return zeilen


def kappa_urteil():
    k = T.kappa()
    ns = sorted(int(n) for n in k["kappa50"])
    werte = ", ".join(f"n = {n}: {zahl(k['kappa50'][str(n)]['kappa50'], 3)}" for n in ns)
    schritte = k["schritte"]
    gruppen = {}
    for s in schritte:
        gruppen.setdefault(s["kategorie"], []).append(f"{s['von']} → {s['nach']}")
    teile = "; ".join(f"{kat}: {', '.join(v)}" for kat, v in gruppen.items())
    return (f"κ50 (hier fällt der Anteil perfekter Aufteilungen unter 0,5; gefroren, {k['meta']['m']} Instanzen je Zelle, exakt per Meet-in-the-middle): {werte}. "
            f"Schritte zwischen benachbarten n, ein Unterschied nur, wenn alle drei Schätzverfahren (linear, logit-linear, logistische Anpassung) übereinstimmen: {teile}. "
            f"Ob κ50 für große n gegen 1 geht, zeigen n ≤ {ns[-1]} nicht.")


# ------------------------------------------------------------------------------------------------ Experiment 5
def halb_unterschrift(s, a5):
    z = a5.zelle
    return (f"Live gerechnet: n = {s.n5}, d = {zahl(s.d5)}, {s.m5} Instanzen, Zufalls-Seed {s.seed}, Ziel „halbe Summe“. "
            f"CJLOSS ist nur bei ungerader Summe anwendbar (bei gerader Summe ist die Basis linear abhängig, Determinante 0): {z['ung']} Instanzen ungerade, {z['ger']} gerade; "
            "verglichen wird nur auf den ungeraden, die geraden sind für CJLOSS „nicht gemessen“, nicht „gescheitert“.")


def halb_tabelle():
    zeilen = []
    for z in T.halb()["zellen"]:
        v = V.verdikt_halb(z["ung"], z["ger"], z["ex_ung"], z["cj_ung"], z["lo_ung"], z["nur_C"], z["nur_L"])
        zeilen.append({"n": z["n"], "d": zahl(z["d_soll"]), "ungerade Summe": z["ung"], "Lösung existiert": z["ex_ung"], "LO findet": z["lo_ung"], "CJLOSS findet": z["cj_ung"],
                       "nur CJLOSS": z["nur_C"], "nur LO": z["nur_L"], "Urteil": v.kategorie})
    return zeilen


def halb_urteil():
    zellen = T.halb()["zellen"]
    kat = [V.verdikt_halb(z["ung"], z["ger"], z["ex_ung"], z["cj_ung"], z["lo_ung"], z["nur_C"], z["nur_L"]).kategorie for z in zellen]
    ung = sum(z["ung"] for z in zellen)
    cj = sum(z["cj_ung"] for z in zellen)
    lo = sum(z["lo_ung"] for z in zellen)
    zaehl = {k: kat.count(k) for k in set(kat)}
    return (f"Über {len(zellen)} Zellen (n = {min(z['n'] for z in zellen)} bis {max(z['n'] for z in zellen)}, gepaart auf Instanzen mit ungerader Summe): LO besser in {zaehl.get('LO besser', 0)} Zellen, "
            f"CJLOSS besser in {zaehl.get('CJLOSS besser', 0)}, kein Unterschied erkennbar in {zaehl.get('kein Unterschied erkennbar', 0)}. "
            f"Zusammen findet CJLOSS {cj} von {ung} Instanzen mit ungerader Summe, LO {lo}. Die Rangfolge aus Experiment 2 gilt beim Ziel „halbe Summe“ also nicht allgemein; "
            "die Ursache ist nicht getestet.")


# ------------------------------------------------------------------------------------------------ Grenzen
def grenzen_tabelle():
    ns = haupt_ns()
    return (
        "| Annahme | Wo sie gilt | Wo sie endet |\n|---|---|---|\n"
        f"| Zufällige Zahlen, gleichverteilt in 1 … 2ᵇ − 1 | alle Messungen hier | Zahlen mit Struktur (Staffelungen, Vielfache, Häufungen) sind nicht gemessen |\n"
        f"| Dichte d = n ÷ log₂(größte Zahl) | Maß für „dünn“ und „dicht“ in dieser Demo | andere Definitionen der Dichte kommen in der Literatur vor |\n"
        f"| Eigene LLL, δ = 0,99, ohne stärkere Reduktion (BKZ) | Experimente 1 bis 3 | stärkere Reduktion ist nicht gemessen; δ und N sind nur an n = 30 abgestimmt |\n"
        f"| n bis {ns[-1]} im Raster (Randzeilen bis {max(T.ns_gitter())}) | Kipppunkte, Kosten | Orakelschwellen der Literatur gelten im Grenzwert großer n; für größeres n ist hier nichts gemessen |\n"
        "| Wahrheit aus exakter Suche | Meet-in-the-middle und DP prüfen jede Lösungsangabe | nur wo die Summe unter 2⁶² liegt; im Raster bis n = 40 |\n"
        "| Ziel „gepflanzt“ | Experimente 1 bis 3 | beim Ziel „halbe Summe“ (Experiment 5) ändert sich die Rangfolge der Gitter |\n"
        f"| Perfekte Aufteilungen gegen κ | exakt gerechnet bis n = {max(int(n) for n in T.kappa()['kappa50'])} | darüber ist nicht gemessen, ob κ50 weiter steigt |\n"
        "| Zeiten | Bänder, belasteter Rechner | nicht Teil der Aussagen; die Zähler (Vertauschungen, Summen, Zellen) sind exakt |\n"
    )


def annahmen_text():
    return (
        "* **Dichte und Ziel.** „Erfolg“ meint das Aufsummieren einer Zeile der reduzierten Basis zum Ziel; „eingesetzte Lösung“ ist die gepflanzte, „irgendeine“ jede. "
        "Oberhalb von d ≈ 1 weichen beide auseinander (Experiment 1), darum steht neben jeder Quote, welche gemeint ist.\n"
        "* **Reduzierte Basis nicht eindeutig.** Bei |μ| = 1/2 hängt das Ergebnis von der Rechenreihenfolge ab (Handbeispiel); Aussagen über Quoten gelten für diese LLL-Fassung.\n"
        "* **CJLOSS bei Σ = 2s nicht anwendbar.** Die Basis ist dann linear abhängig; solche Instanzen werden übersprungen und gezählt („nicht gemessen“).\n"
        "* **Statistik.** Quoten mit 80-%-Wilson-Bereich, gepaarte Vergleiche mit zweiseitigem Vorzeichentest (p < 0,05) auf den Instanzen, in denen genau ein Verfahren gelingt; "
        "sonst „kein Unterschied erkennbar“. Die Regeln stehen in tsg_verdikt.py und sind vor den Läufen festgelegt.\n"
        "* **Zufalls-Seed.** Die Seite rechnet live im gewählten Zufalls-Seed (Standard 9001); die gefrorenen Tabellen stammen aus getrennten Mess-Zufalls-Seeds ab 100000.\n"
        "* **Urheberschaft.** Idee, Modell, Code und Erklärtexte sind KI-gestützt entstanden; die Prüfung ist automatisiert (Orakel-, Rand- und Claims-Tests) plus Stichproben."
    )


def mathe_text():
    return (
        "**Lesehilfe.** aᵢ sind die Zahlen, s ist das Ziel, x ∈ {0,1}ⁿ die Auswahl, b die Bitzahl der größten Zahl. Die Formeln sind Standard; die Zahlen im Text kommen aus den Tabellen.\n\n"
        "Dichte und Generator:\n\n$$d = \\frac{n}{\\log_2 \\max_i a_i}, \\qquad b = \\operatorname{round}(n / d)$$\n\n"
        "Teilsumme (Entscheidung und gesuchte Auswahl):\n\n$$\\sum_{i=1}^{n} a_i x_i = s, \\qquad x_i \\in \\{0,1\\}$$\n\n"
        "LO-Basis (Zeilen), N = ⌊√n⌋ + 2:\n\n$$b_i = (e_i,\\; N a_i)\\ \\ (i = 1,\\dots,n), \\qquad b_{n+1} = (0,\\dots,0,\\; N s)$$\n\n"
        "CJLOSS-Basis (mit 2 skaliert, damit alles ganzzahlig bleibt):\n\n$$b_i = (2e_i,\\; 2N a_i), \\qquad b_{n+1} = (1,\\dots,1,\\; 2N s)$$\n\n"
        "Lösung: Ein reduzierter Vektor mit letzter Koordinate 0 liefert x aus den ersten n Koordinaten. Die Determinante von CJLOSS ist 2ⁿ · N · |2s − Σ|; bei Σ = 2s ist sie 0 (Basis abhängig).\n\n"
        "Partition: Unterschied und Dichte der Zahlen:\n\n$$\\Delta = \\Bigl|\\sum_{i \\in A} a_i - \\sum_{i \\notin A} a_i\\Bigr|, \\qquad \\kappa = \\frac{b}{n}$$\n\n"
        "**Literatur, mit Lesestufe** (V Volltext, T Teile, K Kurzfassung, S Suchtreffer, G Gedächtnis; **vor Veröffentlichung am Original prüfen**):\n\n"
        "* Lagarias und Odlyzko, „Solving low-density subset sum problems“, Journal of the ACM 32 (1985): Gitterverfahren für kleine Dichte (Stufe S). Die Schwelle 0,6463 (Orakel für kürzeste Vektoren) stammt vermutlich aus der Orakelversion dieses Aufsatzes, nicht erst aus Folgeliteratur "
        "(Stufe S, Zuordnung am Original prüfen).\n"
        "* Coster u. a., „An improved low-density subset sum algorithm“, Eurocrypt 1991: Dichte unter 0,9408, wenn kürzeste Vektoren gefunden werden (Stufe K/S; die Zahl steht nicht im Abstract der Journalfassung).\n"
        "* Joux und Węgrzycki, arXiv 2408.16108 (2024): für die LLL-Fassung ist beweisbar nur viel kleinere Dichte abgedeckt (Stufe T).\n"
        "* Karmarkar–Karp-Differenzverfahren und Meet-in-the-middle nach Horowitz/Sahni (Stufe G bzw. K): Lehrbuchstoff.\n"
        "* LLL nach Cohen, Algorithmus 2.6.7, ganzzahlige Fassung (Lehrbuch)."
    )


# ------------------------------------------------------------------------------------------------ LLL-Parameter δ (gefroren)
def _delta_zahl(text):
    zaehler, nenner = text.split("/")
    return int(zaehler) / int(nenner)


def delta_tabelle():
    d = T.delta()
    return [{"δ": zahl(_delta_zahl(z["delta"])), "CJLOSS eingesetzte": f"{z['CJLOSS']['pl']} von {z['m']}", "LO eingesetzte": f"{z['LO']['pl']} von {z['m']}",
             "CJLOSS Vertauschungen (Median)": gross(z["CJLOSS"]["tausch"]), "LO Vertauschungen (Median)": gross(z["LO"]["tausch"])} for z in d["zellen"]]


def delta_urteil():
    """Quoten bei den drei δ; „erkennbar“, wenn der 80-%-Wilson-Bereich von δ = 3/4 den von δ = 99/100 nicht überlappt."""
    d = T.delta()
    zellen = sorted(d["zellen"], key=lambda z: _delta_zahl(z["delta"]))
    unten, oben = zellen[0], zellen[-1]
    teile = []
    for art in ("CJLOSS", "LO"):
        a, b = V.wilson(unten[art]["pl"], unten["m"]), V.wilson(oben[art]["pl"], oben["m"])
        erkennbar = a[1] < b[0] or b[1] < a[0]
        quoten = ", ".join(f"{zahl(_delta_zahl(z['delta']))}: {z[art]['pl']}" for z in zellen)
        teile.append(f"{art} findet die eingesetzte Lösung bei δ = {quoten} von {unten['m']} Instanzen "
                     f"({'die 80-%-Bereiche der kleinsten und größten δ überlappen nicht' if erkennbar else 'kein Unterschied zwischen kleinstem und größtem δ erkennbar'})")
    return (f"LLL-Parameter δ bei n = {d['meta']['n']}, d ≈ {zahl(d['meta']['n'] / zellen[0]['b'])} (gefroren, nur dieser Punkt gemessen, nicht verallgemeinern): " + "; ".join(teile) + ".")
