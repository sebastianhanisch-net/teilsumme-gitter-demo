"""Auswertung der Live-Experimente: Einstellungen, Läufe und Verdikte (reine Funktionen; die App cacht nur die Aufrufe).

Experiment 1 (Gitter kippt?), 4 (Karmarkar–Karp gegen Greedy) und 5 (Falle „halbe Summe“) rechnen live im Zufalls-Seed der Seite; die Experimente 2 und 3
und die κ-Kurve stehen gefroren in daten/ (tsg_tabellen.py)."""

from dataclasses import dataclass

import tsg_constants as C
import tsg_experimente as E
import tsg_tabellen as T
import tsg_verdikt as V

DELTA_BRUCH = {0.75: (3, 4), 0.9: (9, 10), 0.99: (99, 100)}


@dataclass(frozen=True)
class Settings:
    n1: int = C.DEFAULT_N1
    dichten: tuple = C.DEFAULT_DICHTEN
    m1: int = C.DEFAULT_M1
    delta: float = C.DEFAULT_DELTA
    n4: int = C.DEFAULT_N4
    b4: int = C.DEFAULT_B4
    m4: int = C.DEFAULT_M4
    n5: int = C.DEFAULT_N5
    d5: float = C.DEFAULT_D5
    m5: int = C.DEFAULT_M5
    seed: int = C.DEFAULT_SEED


def settings_aus_preset(name, seed=None):
    """Einstellungen einer Voreinstellung (optional mit anderem Zufalls-Seed)."""
    p = dict(C.PRESETS[name])
    p["dichten"] = tuple(sorted(p["dichten"]))
    if seed is not None:
        p["seed"] = seed
    return Settings(**p)


# ------------------------------------------------------------------------------------------------ Experiment 1
@dataclass(frozen=True)
class GitterAnalyse:
    dichten: tuple            # tatsächlich gerechnete Dichten (aufsteigend)
    m: int                    # tatsächlich gerechnete Instanzen je Dichte
    angefragt: tuple          # Wunsch der Seitenleiste
    m_angefragt: int
    geaendert: bool           # Rechenbudget hat Dichten oder Instanzzahl verkleinert
    schaetzung_s: float
    zellen: tuple             # je Dichte ein Wörterbuch aus E.gitter_zelle
    verdikt: dict             # V.verdikt_gitter
    gegenfall: tuple          # V.verdikt_gegenfall je Dichte (CJLOSS)


def analysiere_gitter(s: Settings) -> GitterAnalyse:
    if not (C.DICHTEN_MIN <= len(s.dichten) <= C.DICHTEN_MAX):
        raise ValueError("zwei bis vier Dichten wählen")
    dichten, m, est, geaendert = E.plane_gitterlauf(T.zeiten_fuer_schaetzer(), s.n1, s.dichten, s.m1, C.GRENZE_GITTER_S, C.M1_MIN_GEPLANT)
    dnum, dden = DELTA_BRUCH[s.delta]
    zellen = E.gitter_lauf(s.n1, dichten, m, s.seed, zaehle=s.n1 <= 30, dnum=dnum, dden=dden)
    ds = [z["n"] / z["b"] for z in zellen]
    kc = [z["CJLOSS"]["pl"] for z in zellen]
    kl = [z["LO"]["pl"] for z in zellen]
    verdikt = V.verdikt_gitter(ds, kc, kl, sum(z["nur_C"] for z in zellen), sum(z["nur_L"] for z in zellen), m)
    gegen = V.verdikt_gegenfall(ds, [z["CJLOSS"]["irg"] for z in zellen], kc, m)
    return GitterAnalyse(tuple(dichten), m, tuple(sorted(s.dichten)), s.m1, geaendert, est, tuple(zellen), verdikt, tuple(gegen))


# ------------------------------------------------------------------------------------------------ Experiment 4
@dataclass(frozen=True)
class KKAnalyse:
    zelle: dict
    verdikt: V.Verdikt
    exakt: bool


def analysiere_kk(s: Settings) -> KKAnalyse:
    exakt = s.n4 <= C.N4_EXAKT_BIS
    z = E.kk_zelle(s.n4, s.b4, s.m4, s.seed, exakt=exakt)
    return KKAnalyse(z, V.verdikt_kk(z["besser"], z["gleich"], z["schlechter"], s.m4), exakt)


# ------------------------------------------------------------------------------------------------ Experiment 5
@dataclass(frozen=True)
class HalbAnalyse:
    zelle: dict
    verdikt: V.Verdikt


def analysiere_halb(s: Settings) -> HalbAnalyse:
    z = E.halb_zelle(s.n5, s.d5, s.m5, s.seed)
    return HalbAnalyse(z, V.verdikt_halb(z["ung"], z["ger"], z["ex_ung"], z["cj_ung"], z["lo_ung"], z["nur_C"], z["nur_L"]))


def kippstelle_text(art, analyse):
    """Satz zur Kippstelle eines Gitters (Name + Text aus dem Verdikt)."""
    return ("CJLOSS " if art == "cjloss" else "LO ") + analyse.verdikt[art][1]
