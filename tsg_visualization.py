"""Plotly-Figuren: alle Achsen fest (fixedrange), Beschriftungen als Annotationen, Farben aus tsg_constants."""

import plotly.graph_objects as go

import tsg_constants as C

_LAYOUT = dict(margin=dict(l=50, r=20, t=40, b=50), height=380, dragmode=False, legend=dict(orientation="h", y=-0.22))


def _fest(fig, xtitel, ytitel, yrange=None, xrange=None):
    fig.update_xaxes(title=xtitel, fixedrange=True, range=xrange)
    fig.update_yaxes(title=ytitel, fixedrange=True, range=yrange)
    fig.update_layout(**_LAYOUT)
    return fig


def fig_kipp(zellen):
    """Quote der Instanzen, in denen das Gitter die eingesetzte Lösung findet (durchgezogen) bzw. irgendeine Lösung (gestrichelt), gegen die Dichte."""
    ds = [z["n"] / z["b"] for z in zellen]
    m = zellen[0]["m"]
    fig = go.Figure()
    for art, farbe in (("CJLOSS", C.COLOR_CJLOSS), ("LO", C.COLOR_LO)):
        fig.add_trace(go.Scatter(x=ds, y=[z[art]["pl"] / m for z in zellen], mode="lines+markers", name=f"{art}: eingesetzte Lösung", line=dict(color=farbe), selected=dict(marker=dict(opacity=1)), unselected=dict(marker=dict(opacity=1))))
    fig.add_trace(go.Scatter(x=ds, y=[z["CJLOSS"]["irg"] / m for z in zellen], mode="lines+markers", name="CJLOSS: irgendeine Lösung", line=dict(color=C.COLOR_CJLOSS, dash="dot"), opacity=0.7))
    fig.add_hline(y=0.5, line=dict(color=C.COLOR_GRAU, dash="dash"))
    return _fest(fig, "Dichte d = n ÷ Bitzahl der größten Zahl", "Anteil der Instanzen", yrange=[-0.03, 1.05])


def fig_d50(tab):
    """d50 (Dichte, bei der die Quote der eingesetzten Lösung von links unter 0,5 fällt) gegen n, mit 80-%-Bereich der Bootstrap-Wiederholungen; Orakelschwellen gestrichelt."""
    fig = go.Figure()
    ns = sorted({e["n"] for e in tab["d50"]})
    for art, farbe in (("CJLOSS", C.COLOR_CJLOSS), ("LO", C.COLOR_LO)):
        eintraege = [next(e for e in tab["d50"] if e["n"] == n and e["art"] == art and e["ziel"] == "eingesetzte") for n in ns]
        punkte = [(e["n"], e) for e in eintraege if e["d50"] is not None]
        fig.add_trace(go.Scatter(
            x=[n for n, _ in punkte], y=[e["boot_median"] for _, e in punkte], mode="lines+markers", name=art, line=dict(color=farbe),
            error_y=dict(type="data", symmetric=False, array=[e["p90"] - e["boot_median"] for _, e in punkte], arrayminus=[e["boot_median"] - e["p10"] for _, e in punkte]),
        ))
    for y, text in ((C.SCHWELLE_CJLOSS, f"Literatur, CJLOSS: {str(C.SCHWELLE_CJLOSS).replace('.', ',')}"), (C.SCHWELLE_LO, f"Literatur, LO: {str(C.SCHWELLE_LO).replace('.', ',')}")):
        fig.add_hline(y=y, line=dict(color=C.COLOR_GRAU, dash="dash"))
        fig.add_annotation(x=max(ns), y=y, text=text, showarrow=False, yshift=10, xanchor="right", font=dict(size=11))
    return _fest(fig, "Zahl der Zahlen n", "d50 (Dichte, bei der die Quote unter 0,5 fällt)", yrange=[0, 1.3], xrange=[min(ns) - 3, max(ns) + 3])


def fig_kurven(zellen, titel):
    """Gefrorene Erfolgsquoten der eingesetzten Lösung gegen die Dichte für ein n."""
    ds = [z["n"] / z["b"] for z in zellen]
    fig = go.Figure()
    for art, farbe in (("CJLOSS", C.COLOR_CJLOSS), ("LO", C.COLOR_LO)):
        fig.add_trace(go.Scatter(x=ds, y=[z[art]["pl"] / z["m"] for z in zellen], mode="lines+markers", name=f"{art}: eingesetzte Lösung", line=dict(color=farbe)))
    fig.add_trace(go.Scatter(x=ds, y=[z["CJLOSS"]["irg"] / z["m"] for z in zellen], mode="lines+markers", name="CJLOSS: irgendeine Lösung", line=dict(color=C.COLOR_CJLOSS, dash="dot"), opacity=0.7))
    fig.add_hline(y=0.5, line=dict(color=C.COLOR_GRAU, dash="dash"))
    fig.update_layout(title=titel)
    return _fest(fig, "Dichte d", "Anteil der Instanzen", yrange=[-0.03, 1.05])


def fig_kk(zelle):
    """Karmarkar–Karp gegen Greedy je Instanz: besser / gleich / schlechter."""
    fig = go.Figure(go.Bar(x=["KK besser", "gleich", "KK schlechter"], y=[zelle["besser"], zelle["gleich"], zelle["schlechter"]],
                           marker_color=[C.COLOR_CJLOSS, C.COLOR_GRAU, C.COLOR_LO], text=[zelle["besser"], zelle["gleich"], zelle["schlechter"]], textposition="outside"))
    fig.update_layout(showlegend=False)
    return _fest(fig, "Vergleich je Instanz (kleinerer Unterschied gewinnt)", "Zahl der Instanzen", yrange=[0, zelle["m"] * 1.12])


def fig_kappa(tab):
    """Anteil perfekter Aufteilungen gegen κ = b/n, eine Linie je n (gefroren)."""
    fig = go.Figure()
    ns = sorted({z["n"] for z in tab["zellen"]})
    for n in ns:
        reihe = sorted((z for z in tab["zellen"] if z["n"] == n), key=lambda z: z["kappa"])
        fig.add_trace(go.Scatter(x=[z["kappa"] for z in reihe], y=[z["perfekt"] / z["m"] for z in reihe], mode="lines+markers", name=f"n = {n}"))
    fig.add_hline(y=0.5, line=dict(color=C.COLOR_GRAU, dash="dash"))
    return _fest(fig, "κ = Bitzahl b ÷ Zahl der Zahlen n", "Anteil Instanzen mit perfekter Aufteilung", yrange=[-0.03, 1.05])


def fig_halb(zelle):
    """Ziel „halbe Summe“, Instanzen mit ungerader Summe: wie oft existiert eine Lösung, wie oft finden LO und CJLOSS eine."""
    werte = [zelle["ex_ung"], zelle["lo_ung"], zelle["cj_ung"]]
    fig = go.Figure(go.Bar(x=["Lösung existiert (exakt)", "LO findet", "CJLOSS findet"], y=werte, marker_color=[C.COLOR_GRAU, C.COLOR_LO, C.COLOR_CJLOSS], text=werte, textposition="outside"))
    fig.update_layout(showlegend=False)
    return _fest(fig, f"Instanzen mit ungerader Summe (n = {zelle['n']})", "Zahl der Instanzen", yrange=[0, max(zelle["ung"], 1) * 1.12])
