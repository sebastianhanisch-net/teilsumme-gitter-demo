"""Teilsumme, Partition und Gitter - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Ein Gitterverfahren (LLL) gegen die Teilsumme-Aufgabe: wo es die eingesetzte Lösung findet, wo es kippt, wo es versagt, und die Zahlenpartition daneben
(Greedy, Karmarkar–Karp, exakt). Live gerechnet wird mit dem Zufalls-Seed der Seitenleiste, Teures steht eingefroren in daten/.

Lauffähig mit: streamlit run app.py
"""

# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)
import modul_frisch

modul_frisch.aktualisieren(__file__)      # vor den Hilfsimporten: nach einem Update neu laden, bevor einzelne Namen importiert werden

import streamlit as st

import tsg_constants as C
import tsg_evaluation as EV
import tsg_experimente as E
import tsg_tabellen as T
import tsg_texte as TX
from tsg_layout import dunkles_design, kopf_css
from tsg_presets import (
    bounds,
    init_session_state_defaults,
    load_permalink_settings,
    randomize_seed,
    sidebar_presets,
    sync_query_params,
)
from tsg_visualization import fig_d50, fig_halb, fig_kappa, fig_kipp, fig_kk, fig_kurven

modul_frisch.aktualisieren(__file__)      # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title="Teilsumme, Partition und Gitter – Sebastian Hanisch", layout="wide")


@st.cache_data(show_spinner=False)
def _gitter(settings):
    return EV.analysiere_gitter(settings)


@st.cache_data(show_spinner=False)
def _kk(settings):
    return EV.analysiere_kk(settings)


@st.cache_data(show_spinner=False)
def _halb(settings):
    return EV.analysiere_halb(settings)


def _zeige(verdikt):
    """Verdikt als Streamlit-Element (`success`, `info`, `warning`)."""
    getattr(st, verdikt.art)(verdikt.text)


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in tsg_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🧩 Teilsumme, Partition und Gitter")
st.markdown(TX.einleitung())
st.info(TX.kernbotschaft())

with st.expander("So funktioniert Teilsumme, Partition und Gitter", expanded=True):
    st.markdown(TX.so_funktioniert())
    st.markdown(TX.handbeispiel_text())

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, die aktive Voreinstellung ist hervorgehoben
    st.header("⚙️ Einstellungen")
    st.markdown("**Experiment 1: Wo kippt das Gitter?**")
    n1 = st.slider("Zahl der Zahlen n", *bounds("n1_slider"), key="n1_slider", help="Wie viele Zahlen die Teilsumme-Aufgabe hat (live, beide Gitter).")
    dichten = st.multiselect("Dichten d (zwei bis vier)", options=C.DICHTE_WAHL, key="dichten_multi", max_selections=C.DICHTEN_MAX,
                             help="Dichte d = n ÷ Bitzahl der größten Zahl; die Bitzahl ist ganz, die gerechnete Dichte daher nur ungefähr der Wunsch.")
    m1 = st.slider("Instanzen je Dichte", *bounds("m1_slider"), key="m1_slider", help="Mehr Instanzen: sicherere Quoten, aber längere Rechenzeit (das Rechenbudget kürzt, wenn es zu lang wird).")
    delta = st.selectbox("LLL-Parameter δ", C.DELTA_WAHL, key="delta_select", help="Wie streng die Reduktion ist; nahe 1 ist stärker und langsamer. Alle drei Werte sind nachgemessen, aber nur an einem Punkt (n = 30, d ≈ 0,7).")
    st.markdown("**Experiment 4: Zahlenpartition**")
    n4 = st.slider("Zahl der Zahlen n", *bounds("n4_slider"), key="n4_slider", help="Greedy und Karmarkar–Karp laufen für alle n; exakt gerechnet wird nur bis n = 32.")
    b4 = st.slider("Bitzahl b der Zahlen", *bounds("b4_slider"), key="b4_slider", help="Die Zahlen liegen gleichverteilt in 1 … 2^b − 1; κ = b ÷ n.")
    m4 = st.slider("Instanzen", *bounds("m4_slider"), key="m4_slider", step=10, help="Wie viele Zufallsinstanzen verglichen werden.")
    st.markdown("**Experiment 5: Falle „halbe Summe“**")
    n5 = st.slider("Zahl der Zahlen n", *bounds("n5_slider"), key="n5_slider", help="Nur bis n = 20: dort rechnet das Gitter live und die Wahrheit ist schnell bekannt.")
    d5 = st.selectbox("Dichte d", C.D5_WAHL, key="d5_select", help="Bei d = 1,25 und 1,5 gibt es für die halbe Summe fast immer eine Lösung (kleinster gemessener Anteil: n = 20, d = 1,25, gerade Summe, 122 von 136 Instanzen).")
    m5 = st.slider("Instanzen ", *bounds("m5_slider"), key="m5_slider", step=10, help="Wie viele Zufallsinstanzen verglichen werden (nur die mit ungerader Summe zählen für CJLOSS).")
    st.markdown("**Zufall**")
    seed = st.number_input("Zufalls-Seed der Instanzen", *bounds("seed_input"), key="seed_input", step=1)
    st.button("🎲 Neue Instanzen generieren", width="stretch", on_click=randomize_seed)

sync_query_params({"n1_slider": int(n1), "dichten_multi": list(dichten), "m1_slider": int(m1), "delta_select": float(delta), "n4_slider": int(n4), "b4_slider": int(b4),
                   "m4_slider": int(m4), "n5_slider": int(n5), "d5_select": float(d5), "m5_slider": int(m5), "seed_input": int(seed)})

einstellungen = EV.Settings(int(n1), tuple(sorted(dichten)), int(m1), float(delta), int(n4), int(b4), int(m4), int(n5), float(d5), int(m5), int(seed))

# --- Experiment 1 (Primäransicht, live) -----------------------------------------------------------------------------------------------------

st.markdown("## 🎯 Ergebnis: Wo kippt das Gitterverfahren?")
if len(einstellungen.dichten) < C.DICHTEN_MIN:
    st.warning("Bitte mindestens zwei Dichten wählen: erst zwei Punkte zeigen, wo die Quote fällt.")
else:
    plan = E.plane_gitterlauf(T.zeiten_fuer_schaetzer(), einstellungen.n1, einstellungen.dichten, einstellungen.m1, C.GRENZE_GITTER_S, C.M1_MIN_GEPLANT)
    with st.spinner(f"Rechne beide Gitter auf {plan[1]} Instanzen je Dichte (geschätzt {plan[2]:.0f} s) …"):
        a1 = _gitter(einstellungen)
    st.caption(TX.gitter_unterschrift(einstellungen, a1))
    if a1.geaendert:
        st.info(TX.budget_hinweis(einstellungen, a1))
    c1, c2, c3 = st.columns(3)
    c1.metric("CJLOSS: Quote bei der niedrigsten Dichte", f"{a1.zellen[0]['CJLOSS']['pl']} von {a1.m}", delta="eingesetzte Lösung", delta_color="off")
    c2.metric("LO: Quote bei der niedrigsten Dichte", f"{a1.zellen[0]['LO']['pl']} von {a1.m}", delta="eingesetzte Lösung", delta_color="off")
    c3.metric("Instanzen mit Σ = 2s (übersprungen)", f"{sum(z['uebersprungen'] for z in a1.zellen)}", delta="CJLOSS dort nicht anwendbar", delta_color="off")
    st.plotly_chart(fig_kipp(a1.zellen), width="stretch", key="kipp_chart")
    st.dataframe(TX.gitter_tabelle(a1), hide_index=True, width="stretch")

    st.markdown("## ❓ Kernfrage: Bis zu welcher Dichte findet das Gitter die eingesetzte Lösung?")
    st.info(EV.kippstelle_text("cjloss", a1))
    st.info(EV.kippstelle_text("lo", a1))
    _zeige(a1.verdikt["vergleich"])
    for text in TX.gegenfall_saetze(a1):
        st.info(text)

st.markdown("---")

# --- Experiment 2 (gefroren) ----------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 2: Der Kipppunkt sinkt mit n")
tab = T.gitter()
st.caption(TX.e2_unterschrift(tab))
st.plotly_chart(fig_d50(tab), width="stretch", key="d50_chart")
st.dataframe(TX.d50_tabelle(), hide_index=True, width="stretch")
for text in TX.d50_urteile():
    st.info(text)
n_wahl = st.radio("Quote der eingesetzten Lösung gegen die Dichte für n =", T.ns_gitter(), horizontal=True, key="e2_n")
st.plotly_chart(fig_kurven(T.zellen_von(n_wahl), f"n = {n_wahl}: {TX.zellen_unterschrift(n_wahl)}"), width="stretch", key="kurven_chart")
st.info(TX.paar_urteil())
st.markdown("**Der LLL-Parameter δ ist kein Nebenparameter** (gefroren, ein Punkt):")
st.dataframe(TX.delta_tabelle(), hide_index=True, width="stretch")
st.info(TX.delta_urteil())

st.markdown("---")

# --- Experiment 3 (gefroren) ----------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 3: Was kostet was?")
st.caption(TX.e3_unterschrift())
st.dataframe(TX.kosten_tabelle(), hide_index=True, width="stretch")
for text in TX.kosten_urteile():
    st.info(text)

st.markdown("---")

# --- Experiment 4 (live + gefroren) ---------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 4: Karmarkar–Karp, Greedy, exakt – und wann geht die Aufteilung auf?")
a4 = _kk(einstellungen)
st.caption(TX.kk_unterschrift(einstellungen, a4))
st.plotly_chart(fig_kk(a4.zelle), width="stretch", key="kk_chart")
st.dataframe(TX.kk_tabelle(a4), hide_index=True, width="stretch")
_zeige(a4.verdikt)
st.markdown("**Anteil der Instanzen mit perfekter Aufteilung gegen κ = b ÷ n** (gefroren, exakt gerechnet)")
st.plotly_chart(fig_kappa(T.kappa()), width="stretch", key="kappa_chart")
st.info(TX.kappa_urteil())

st.markdown("---")

# --- Experiment 5 (live + gefroren) ---------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 5: Falle – Rangfolge und Dichte auf „halbe Summe“ übertragen")
a5 = _halb(einstellungen)
st.caption(TX.halb_unterschrift(einstellungen, a5))
st.plotly_chart(fig_halb(a5.zelle), width="stretch", key="halb_chart")
_zeige(a5.verdikt)
st.markdown("**Gefroren, größere Stichprobe (Ziel halbe Summe, Instanzen mit ungerader Summe):**")
st.dataframe(TX.halb_tabelle(), hide_index=True, width="stretch")
st.info(TX.halb_urteil())

st.markdown("---")

# --- Grenzen --------------------------------------------------------------------------------------------------------------------------------

st.subheader("🚧 Wo die Annahmen enden")
st.markdown(TX.grenzen_tabelle())

with st.expander("⚠️ Annahmen, Grenzen und bekannte Probleme"):
    st.markdown(TX.annahmen_text())

with st.expander("📐 Mathematische Formulierung"):
    st.markdown(TX.mathe_text())

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html)."
)
