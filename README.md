# Teilsumme, Partition und Gitter – Streamlit-Demo

Repo `github.com/sebastianhanisch-net/teilsumme-gitter-demo`; Adresse der App nach dem Deploy: `sebastianhanisch-teilsumme-gitter-demo` (Streamlit-Workspace `sebastianhanisch-net`, Stand: nicht deployed).

Stück 5 der **Rucksack-Familie** (Reihe „Konzepte“) für die Website „Sebastian Hanisch – Operations Research und Machine Learning“. Die Teilsumme ist der Sonderfall des Rucksacks mit Wert = Gewicht; sie wird für Gitterverfahren und Tabellen-DP erst bei einer bestimmten **Dichte** schwer (die Kosten der exakten Meet-in-the-middle-Suche hängen nur von n ab). Die Demo misst, wo ein Gitterverfahren (LLL-Reduktion, zwei Gitter: LO und CJLOSS) die Teilsumme noch löst, wo es kippt, was es gegen die exakte Suche kostet und was passiert, wenn man dasselbe Verfahren auf die **Zahlenpartition** anwendet, bei der Karmarkar–Karp (Differenzverfahren) ohne Gitter den Unterschied schon bei großen n weit unter den des Greedy-Verfahrens drückt (nicht unbedingt auf 0). Gegenlage zu Stück 1 (`rucksack-core-demo`): dort wandert die Schwelle, ab der Branch-and-Bound schwer wird, mit n nach oben; hier sinkt der Kipppunkt des Gitterverfahrens mit n.

## Kernfrage

Wie dünn müssen n Zahlen liegen, damit ein Gitterverfahren die eingesetzte Teilsumme-Lösung findet, und hängt diese Grenze von n ab?

**Kernbotschaft.** Der Punkt, an dem das Gitterverfahren nur noch jede zweite eingesetzte Auswahl wiederfindet (d50), sinkt mit n: beim besseren Gitter (CJLOSS) von d = 1,11 bei n = 20 auf 0,65 bei n = 50, beim einfacheren (LO) von 0,89 auf 0,48 (Zufallsinstanzen, 40 bis 60 je Zelle). Die Schwellen 0,6463 und 0,9408 der Literatur gelten im Grenzwert großer n und mit einem Löser für kürzeste Gittervektoren; bei n ≤ 50 sind sie nur Orientierung. Gegenfall: oberhalb von d ≈ 1 gibt es bei n = 20 und 30 oft mehrere Lösungen (Deutung); CJLOSS findet dort meist irgendeine (n = 20 ab d = 1,11, n = 30 ab d = 1,25), die eingesetzte aber nur in einem Teil der Instanzen, ab d = 1,25 in höchstens 16 von 60. Bei n = 40 findet es kaum noch eine, bei n = 50 keine (Zahlen unten). Beim Ziel „halbe Summe“ (Partition) liegt LO bei n = 20 und 30 vorn; CJLOSS findet auf ungerader Summe nur wenig (28 von 892 Instanzen aus sechs Zellen, davon 25 bei n = 40, d = 1,5, wo es vorn liegt).

## Modell

* **Teilsumme.** n Zahlen aᵢ gleichverteilt in 1 … 2ᵇ − 1, Ziel s. **Dichte** d = n ÷ log₂(größte Zahl); der Generator setzt b = round(n ÷ d). Zwei Ziele, nicht verwechseln: **„gepflanzt“** (jede Zahl kommt mit Wahrscheinlichkeit 1/2 in die eingesetzte Auswahl, eine Lösung existiert immer; Hauptmessung) und **„halb“** (s = ⌊Σ ÷ 2⌋, die Zahlenpartition; eine Lösung gibt es nur manchmal).
* **Gitter.** LO (Lagarias/Odlyzko): Zeilen (eᵢ, N·aᵢ) und (0, N·s). CJLOSS (Coster u. a., mit 2 skaliert): (2eᵢ, 2N·aᵢ) und (1, …, 1, 2N·s). N = ⌊√n⌋ + 2. Eigene ganzzahlige LLL (Cohen, Algorithmus 2.6.7; bei |μ| = 1/2 wird nicht gekürzt), δ = 0,99 (außer im δ-Vergleich), Zähleinheit **Vertauschungen** benachbarter Zeilen. Die reduzierte Basis ist nicht eindeutig; „LO scheitert“ gilt für diese Fassung, nicht für die Instanz (Handbeispiel).
* **Erfolg** = eine Zeile der reduzierten Basis ergibt durch Aufsummieren eine Teilmenge mit Summe s („irgendeine Lösung“); **„eingesetzte“** = genau die gepflanzte. Soweit nichts anderes steht, meinen Quoten und d50 die eingesetzte Lösung. Die Wahrheit (existiert eine Lösung, wie viele) kommt nie aus dem Gitter, sondern aus Meet-in-the-middle, Bitset-DP und Aufzählung.
* **CJLOSS bei Σ = 2s.** Die Basis ist dann linear abhängig (Determinante 0), das Verfahren nicht anwendbar: solche Instanzen werden übersprungen und gezählt, in den gefrorenen Zellen kam das nie vor. Beim Ziel „halb“ trifft es jede Instanz mit gerader Summe; sie sind für CJLOSS „nicht gemessen“, nicht „gescheitert“.
* **Partition.** Unterschied |Σ_A − Σ_B|; Greedy, Karmarkar–Karp (KK), exakt (Meet-in-the-middle, Bitset-DP, Aufzählung). „Perfekt“ = Unterschied 0 (gerade Summe) bzw. 1; κ = b ÷ n. Verhältnisse: Median der Verhältnisse je Instanz, Nenner mindestens 1.
* **d50** = erste Unterschreitung von 0,5 von links, linear interpoliert; Bootstrap mit 400 Wiederholungen, Angabe Median [p10; p90] (80-%-Bereich; „überlappen nicht“ meint diese Bereiche). Vergleiche: Anteile mit 80-%-Wilson-Bereich, gepaart mit zweiseitigem Vorzeichentest (p < 0,05) auf den Instanzen, in denen genau ein Verfahren gelingt; sonst „kein Unterschied erkennbar“. Die Regeln stehen in `tsg_verdikt.py` und sind vor den Läufen festgelegt.
* **Zufall.** SplitMix64 (`tsg_rng.py`, Kopie des Moduls von Stück 1); Zufalls-Seed je Instanz aus (Bereich, n, b, Nummer, Ziel). Die Seite rechnet live im Zufalls-Seed der Seitenleiste (Standard 9001, dort sind die Voreinstellungen abgestimmt); die gefrorenen Tabellen stammen aus getrennten Mess-Zufalls-Seeds ab 100000.

## Methodik

Fünf Experimente: (1) **Wo kippt das Gitterverfahren?** live, zwei bis vier Dichten, beide Gitter auf denselben Instanzen, Rechenbudget mit Zeitschätzung und Spinner; (2) **Der Kipppunkt sinkt mit n**, gefroren, n = 20 bis 70, dazu der LLL-Parameter δ; (3) **Was kostet was?**, gefroren, Vertauschungen, DP-Zellen, Meet-in-the-middle-Summen, Zeitbänder; (4) **Karmarkar–Karp, Greedy, exakt** live, dazu der Anteil perfekter Aufteilungen gegen κ gefroren; (5) **Falle: auf die halbe Summe übertragen** live (n ≤ 20) und gefroren (n = 20, 30, 40). Gefrorene Tabellen erzeugt `tools/tsg_make_tables.py` (`--check` rechnet kleine Zellen neu); die Voreinstellungen prüft `tools/tsg_preset_seeds.py`.

## Befunde (gemessen, keine Behauptungen)

Alle Zahlen: δ = 0,99, N = ⌊√n⌋ + 2, Quoten für die eingesetzte Lösung, Dichte als Bitlängen-Raster. Jede neu gemessene Zahl steht in `tests/test_claims.py`, gelesen aus den eingefrorenen Tabellen in `daten/`.

| Frage | Befund |
|---|---|
| Sinkt der Kipppunkt mit n? | d50 (Median [p10; p90]) fällt bei beiden Gittern von n = 20 bis 50 in jedem Schritt, die 80-%-Bereiche benachbarter n überlappen nirgends. LO: 0,892 [0,874; 0,928] (n = 20), 0,698 [0,683; 0,714] (30), 0,585 [0,568; 0,605] (40), 0,482 [0,469; 0,500] (50). CJLOSS: 1,111 [1,093; 1,150] (20), 1,011 [0,986; 1,037] (30), 0,751 [0,741; 0,826] (40), 0,649 [0,632; 0,664] (50). 16 Dichtepunkte von 0,3 bis 1,5; 60, 60, 50, 40 Instanzen je Zelle. |
| Und bei n = 60, 70? | **Randbefund ohne Urteil** (20 bzw. 12 Instanzen, 8 Dichtepunkte; der Bootstrap-Bereich zeigt die kleine Zahl nicht): LO 0,400 [0,389; 0,423] (60), 0,363 [0,338; 0,380] (70); CJLOSS 0,528 [0,514; 0,550] (60), 0,463 [0,449; 0,474] (70). |
| Ist CJLOSS besser als LO? | Auf denselben Instanzen (Vorzeichentest je Zelle) von 64 Zellen in 33 „CJLOSS besser“, in 0 „LO besser“, in 13 kein Unterschied erkennbar, in 18 beide gleich; in den 16 Randzellen 6, 0, 5, 5. Gilt für das Ziel „gepflanzt“, nicht für „halbe Summe“. |
| Ist δ ein Nebenparameter? | Nein, aber nur an einem Punkt gemessen (n = 30, d ≈ 0,70, 60 Instanzen): CJLOSS findet die eingesetzte Lösung bei δ = 0,75 in 22, bei 0,90 in 57, bei 0,99 in 60 Instanzen; LO in 4, 16 und 27. Nicht verallgemeinern. |
| Was passiert oberhalb von d ≈ 1? | Gegenfall: bei n = 20, d = 1,25 findet CJLOSS in 57 von 60 Instanzen irgendeine Lösung, aber nur in 16 die eingesetzte (0 von 60 Instanzen haben genau eine Lösung); bei n = 30, d = 1,50 in 50 gegen 0. Die „irgendeine“-Quote von CJLOSS steigt oberhalb von d = 1 wieder (n = 30: 31 von 60 bei d = 1,11, 50 von 60 bei 1,50; n = 40: 2 von 50 bei 1,11, 13 von 50 bei 1,48; n = 50: nie). „Weil mehr Lösungen existieren“ ist Deutung. |
| Was kostet das Gitter, was die exakte Suche? | Zeiten sind Bänder (3 bis 7 Läufe, Python-LLL gegen numpy-Meet-in-the-middle). LLL (CJLOSS, d = 0,5): n = 20 etwa 0,0085 s bei 934 Vertauschungen, n = 50 etwa 0,243 s bei 7.713, n = 80 etwa 1,02 s bei 16.648; bei n = 70 und 80 findet die LLL bei d = 0,5 schon nichts mehr (0 von 3 Läufen), bei n = 60 3 von 4. Meet-in-the-middle bei d = 0,8: n = 40 etwa 0,081 s, n = 44 etwa 0,624 s. Bei d = 0,8 und n = 40 ist LLL im Median etwas schneller (etwa 0,053 s; die Zeitbänder überlappen), **findet aber nur etwa die Hälfte**: im Raster 26 von 50 Instanzen bei d = 0,80 (Messwert dieser Stichprobe; ein frischer Zufalls-Seed mit 100 Instanzen gab 41 von 100); Meet-in-the-middle als exakte Suche findet sie in allen Läufen. Zeit gegen Zuverlässigkeit. |
| Wo liegt die Schwelle der perfekten Partition? | κ50 (der Anteil perfekter Aufteilungen fällt unter 0,5; 300 Instanzen je Zelle, exakt): 0,905 (n = 12), 0,905 (16), 0,918 (20), 0,931 (24), 0,938 (28), 0,936 (32). Mit drei Schätzverfahren (Unterschied nur, wenn alle drei übereinstimmen): steigt von 16 auf 20 und von 24 auf 28; die Schritte 12 → 16, 20 → 24 und 28 → 32 sind einzeln nicht unterscheidbar. Ob κ50 für große n gegen 1 geht, zeigen n ≤ 32 nicht; weder „monoton“ noch „nicht monoton“ ist belegt. |
| Ist KK besser als Greedy? | n = 160, b = 40 (300 Instanzen): Median des Unterschieds Greedy 3,565e9, KK 6.034, Median der Verhältnisse je Instanz 1,815e-6, KK besser in 300 von 300. n = 20: KK gleich dem Optimum in 3 von 300. **Gegenfall:** KK schlechter als Greedy in höchstens 15 von 300 (b = 40, n = 10 bis 32: 6, 15, 7 von 300 für n = 10, 16, 20; 3, 2 von 200 für n = 24, 28; 1 von 150 für n = 32; für n = 80 und 160 keiner), bei b = 16 in 13 von 300 (n = 10) und 9 von 300 (n = 20). |
| Gilt das auf die halbe Summe übertragen? | Nein (300 Instanzen je Zelle, gepaart auf Instanzen mit ungerader Summe): LO besser in 4 Zellen, CJLOSS besser in 1 (n = 40, d = 1,5: 25 gegen 4 Erfolge, nur CJLOSS 23, nur LO 2), kein Unterschied erkennbar in 1. n = 20, d = 1,25: 0 gegen 43; n = 20, d = 1,5: 1 gegen 75; n = 30: 0 gegen 15 und 0 gegen 31. Zusammen findet CJLOSS 28 von 892 Instanzen, LO 168; „CJLOSS findet nichts“ gilt also nicht. Eine Lösung existiert bei d = 1,25 und 1,5 fast immer; der kleinste Anteil ist n = 20, d = 1,25 bei gerader Summe (122 von 136 Instanzen). Dass die dichte Basis bei ungerader Summe die Ursache ist, ist **Deutung**, nicht getestet. |

## Ehrliche Grenzen

* **Kein BKZ, eigene LLL.** Eine stärkere Reduktion ist nicht gemessen; δ und N sind nur an n = 30 abgestimmt (δ = 0,99 gesetzt, nicht optimal).
* **Schwellen der Literatur.** 0,6463 und 0,9408 sind Orakel-Schwellen im Grenzwert großer n; bei n ≤ 70 sind sie nur Orientierung. Mit LLL allein ist der *bewiesene* Satz viel schwächer (Joux/Węgrzycki, Stufe T). Eine Quelle für „LLL löst in kleinen Dimensionen Instanzen bis etwa Dichte 0,94“ wurde nicht gefunden; hier bricht CJLOSS bei n = 50 schon bei 0,65 ein.
* **Wahrheit nur teilweise.** Die exakte Suche (Meet-in-the-middle) rechnet für Summen unter 2⁶²; im Raster bis n = 40. Die Spalte „genau eine Lösung“ der gefrorenen Zellen ist nur für n ≤ 30 vollständig gezählt; die Seite zählt live nur bis n = 30.
* **Zufällige Zahlen.** Zahlen mit Struktur (Staffelungen, Vielfache, Häufungen) sind nicht gemessen; andere Definitionen der Dichte kommen in der Literatur vor.
* **Genauigkeit der Zahlen.** d50 und κ50 sind zwischen Rasterpunkten interpoliert (Dichte als Bitlängen-Raster): die dritte Stelle ist nicht belastbar, die Werte sind als „etwa“ mit zwei Stellen zu lesen. Die Mediane der Partitionszeile sind Einzelstichproben mit festen Zufalls-Seeds; bei einem frischen Zufalls-Seed bleibt die Größenordnung, die vierte Stelle nicht.
* **Stichprobe.** 80-%-Bereiche und Vorzeichentest sind Entscheidungsregeln, kein Beweis; Randzeilen (n = 60, 70) und die κ-Schritte haben wenige Instanzen bzw. nur n ≤ 32. Zeiten sind Bänder auf einem belasteten Rechner und nicht Teil der Aussagen.
* **Live-Rechenzeit.** Experiment 1 rechnet im Browser des Servers; das Rechenbudget schätzt aus den gefrorenen Zeiten und kürzt Instanzen und Dichtepunkte (Schätzung ÷ gemessen auf diesem Rechner 0,83 bis 1,03; die Rechenzeit der Streamlit-Cloud ist nicht gemessen).

## Befunde und Korrekturen gegenüber dem Plan

Alle Zahlen wurden mit den eigenen Modulen und neuen Mess-Zufalls-Seeds neu gemessen; der Plan nannte sie als Erwartung. Die Kernaussagen halten, die Zahlen weichen im Rahmen der 80-%-Bereiche ab:

* **d50.** Plan LO 0,887 / 0,701 / 0,548 / 0,467, CJLOSS 1,139 / 0,974 / 0,814 / 0,614 (n = 20, 30, 40, 50); neu LO 0,892 / 0,698 / 0,585 / 0,482, CJLOSS 1,111 / 1,011 / 0,751 / 0,649. Kernbotschaft entsprechend neu geschrieben (1,11 auf 0,65 statt 1,14 auf 0,61).
* **Gepaarter Vergleich.** Plan: 34 von 64 „CJLOSS besser“, 11 kein Unterschied, 19 gleich; neu 33, 13, 18, weiterhin 0 „LO besser“.
* **κ50.** Plan 0,893 / 0,907 / 0,925 / 0,929 / 0,940 / 0,937, Schritt 12 → 16 „steigt“, 24 → 28 „nicht unterscheidbar“; neu 0,905 / 0,905 / 0,918 / 0,931 / 0,938 / 0,936, **12 → 16 nicht unterscheidbar, 24 → 28 steigt**. Gesagt wird deshalb nur, welche Schritte nach der Regel unterscheidbar sind, nicht „κ50 steigt von … auf …“.
* **Gegenfall d > 1.** Plan n = 20, d = 1,25: 53 / 14 / 5 von 60 (irgendeine / eingesetzte / eindeutig); neu 57 / 16 / **0**. Der Anteil eindeutiger Instanzen (5 von 60) ist nicht reproduziert; der Gegenfall selbst schon.
* **KK-Gegenfall.** Plan höchstens 11 von 300 (b = 40, n = 10 bis 32) und 9 von 300 (n = 10), 10 von 300 (n = 20) bei b = 16; neu höchstens 15 von 300 (n = 16, b = 40) und bei b = 16 13 von 300 (n = 10), 9 von 300 (n = 20).
* **Kosten.** Plan: LLL findet bei d = 0,8 und n = 40 in 28 von 50 Instanzen; neu im Raster 26 von 50 bei d = 0,80. Die Zeitläufe mit 3 bis 5 Läufen liefern keine Quote: bei n = 40 und 44 fand LLL in den Zeitläufen keine eingesetzte Lösung (0 von 5, 0 von 3), bei n = 30 4 von 5; die Quote steht im Raster.
* **Halbsumme.** Plan 25 von 890 Instanzen, n = 40, d = 1,5: 20 gegen 3; neu 28 von 892, n = 40, d = 1,5: 25 gegen 4.
* **Zeitschätzer.** Zahlen im Plan: keine. Schätzung ÷ gemessen auf diesem Rechner: 0,83 (Voreinstellung „Das Gitter kippt“), 0,98 („Leichter Bereich“), schwerster Fall (n = 40) 1,02; innerhalb der geforderten 0,5 bis 2.
* **δ.** Plan (n = 30, d = 0,698, 20 Instanzen): CJLOSS 20 von 20 bei δ = 0,99 gegen 6 von 20 bei 3/4, LO 13 gegen 1; neu 60 Instanzen (d ≈ 0,70) mit zusätzlicher Stufe δ = 0,90: CJLOSS 60, 57, 22, LO 27, 16, 4 (δ = 0,99, 0,90, 0,75). Die Richtung hält, die Quoten sind bei 60 Instanzen niedriger (LO 27 von 60 gegen 13 von 20).

## Tests

227 Tests (Gesamtlauf lokal 163 Sekunden): Handbeispiel und Randfälle der Kernmodule, Kopier-Test, Orakel-Tests, Verdikte, Experimente (Schätzer, Rechenbudget), eingefrorene Tabellen und Aussagen (`tests/test_claims.py`), Voreinstellungen, Texte, Oberfläche, Layout, Footer, Laufzeit-Importe. Es gibt keine Zeit-Asserts: Zeiten sind Eingabe oder Band, nie Prüfgröße.

## Verifikation

- **Kern:** Zähler gegeneinander (Meet-in-the-middle, Zählungs-DP, Aufzählung), LLL in zwei unabhängigen Fassungen und in Lehrbuch-Fassungen mit Brüchen, Reduziertheit nach Definition, Determinanten, Unimodularität; Randfälle (Ziel 0, Ziel = Σ, **Σ = 2s**, n = 1, gleiche Zahlen, δ-Grenzen); Handbeispiel Teilsumme und Partition (`tests/test_handbeispiel.py`).
- **Kopien:** `tsg_rng.py` und `tsg_dp.py` sind byte-gleiche Kopien der Module von Stück 1 (Kopier-Test mit Prüfsumme und eingefrorenen Werten).
- **Verdikte:** jede Funktion in jedem Fall (besser, schlechter, Gleichstand, kein Effekt, Rauschen, leer), jede Schwelle an ihrer Grenze (`tests/test_verdicts.py`).
- **Orakel:** `tests/test_oracle_teilsumme_gitter.py` rechnet Lösungszahlen, exakte Unterschiede, KK/Greedy-Grenzen und jede Zelle der Experimente gegen Aufzählung nach.
- **Daten und Aussagen:** `tests/test_daten.py` (Zähler, Identitäten, d50 aus den Zellen neu, `--check` rechnet kleine Zellen neu), `tests/test_claims.py` (jede Zahl dieser README).
- **Voreinstellungen:** `tools/tsg_preset_seeds.py` prüft jede im Standard-Zufalls-Seed 9001 und in den Mess-Zufalls-Seeds 100001 bis 100020 (bestätigt bei mindestens 18 von 20); `tests/test_presets.py` liest das Ergebnis.
- **Oberfläche:** AppTest-Rauchtest (jeder Button, jeder Regler an Minimum und Maximum), Layout, Footer, Laufzeit-Importe, Modul-Frische.

## Dateistruktur

| Datei | Zweck |
|---|---|
| `app.py` | Streamlit-App: fünf Experimente, Grenzen, Annahmen, Mathematik |
| `modul_frisch.py` | lädt Hilfsmodule nach einem Update neu (Streamlit Cloud) |
| `tsg_rng.py`, `tsg_dp.py` | Kopien aus Stück 1: SplitMix64 mit `mix_seed`, `rand_bits`; Rucksack-DP (hier nur Prüfer) |
| `tsg_instanz.py` | Generator (b = round(n ÷ d)), Ziele gepflanzt und halb |
| `tsg_exakt.py` | Meet-in-the-middle, Bitset-DP, Aufzählung: Lösungszahl, kleinster Unterschied |
| `tsg_lll.py`, `tsg_gitter.py` | ganzzahlige LLL mit Zählern; LO- und CJLOSS-Basis, Auslesen der Lösung |
| `tsg_partition.py` | Greedy, Karmarkar–Karp mit Rücklauf |
| `tsg_experimente.py` | Zellen der Experimente, d50 und κ50 mit Bootstrap, Rechenbudget |
| `tsg_verdikt.py` | Verdikt-Funktionen (reine Funktionen, vorab festgelegte Regeln) |
| `tsg_evaluation.py`, `tsg_tabellen.py`, `tsg_texte.py` | Auswertung der Live-Experimente, gefrorene Tabellen, Texte |
| `tsg_constants.py`, `tsg_presets.py`, `tsg_layout.py`, `tsg_visualization.py` | Konstanten, Voreinstellungen und Permalink, fester Kopf, Plotly-Abbildungen |
| `daten/tsg_*.json` | gefrorene Tabellen (Gitter, Halbsumme, κ, KK, δ, Kosten) und Ergebnis der Voreinstellungen |
| `tools/tsg_make_tables.py`, `tools/tsg_preset_seeds.py` | Erzeugen und Prüfen der Tabellen und Voreinstellungen |
| `tests/` | Tests (siehe Verifikation) |
| `.github/workflows/tests.yml`, `.streamlit/config.toml`, `requirements*.txt` | CI, Streamlit-Einstellungen, Abhängigkeiten |

## Bewusst nicht umgesetzt

* **BKZ und stärkere Reduktion:** nur LLL, damit der Zähler (Vertauschungen) eindeutig bleibt.
* **Live-κ-Kurve:** die Kurve des Anteils perfekter Aufteilungen gegen κ ist gefroren (n = 12 bis 32).
* **Größere n im Raster:** n = 60 und 70 nur als Randzeilen, darüber nichts gemessen.
* **Näherungsschema (FPTAS) und Scheduling mit LPT:** gehören zu anderen Demos des Portfolios.

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

## Urheberschaft

Idee, Modell, Code und Erklärtexte sind KI-gestützt entstanden; die Prüfung ist automatisiert (Orakel-, Rand- und Claims-Tests, Vergleich der Zähler gegeneinander) und durch Stichproben ergänzt. Die Literaturangaben in der App tragen eine Lesestufe und sind vor einer Veröffentlichung am Original zu prüfen.

Gebaut mit Streamlit, Plotly und NumPy.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).
