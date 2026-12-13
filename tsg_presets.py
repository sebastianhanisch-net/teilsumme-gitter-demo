"""Permalink (Begrenzen/Einrasten), Voreinstellungen und Zufalls-Seed-Button (Standardmuster aus dem Demo-Portfolio, angepasst an Auswahllisten)."""

import random
from dataclasses import dataclass

import streamlit as st

import tsg_constants as C


def _dichten_aus_text(text):
    teile = [t for t in str(text).split(",") if t.strip()]
    werte = sorted({float(t) for t in teile})
    return [w for w in werte if w in C.DICHTE_WAHL][: C.DICHTEN_MAX]


def _dichten_zu_text(werte):
    return ",".join(f"{w:g}" for w in sorted(werte))


@dataclass(frozen=True)
class SettingSpec:
    url_param: str
    caster: object
    default: object
    lo: float | None = None
    hi: float | None = None
    erlaubt: tuple | None = None        # Auswahllisten: nur diese Werte gelten
    zu_text: object = str               # Wert → Text der Adresszeile
    norm: object = None                 # Vergleichsform (für Listen: sortiert)

    def gleich(self, a, b):
        return (self.norm(a) == self.norm(b)) if self.norm else a == b


SETTING_SPECS = {
    "n1_slider": SettingSpec("n1", int, C.DEFAULT_N1, C.N1_MIN, C.N1_MAX),
    "dichten_multi": SettingSpec("d1", _dichten_aus_text, list(C.DEFAULT_DICHTEN), zu_text=_dichten_zu_text, norm=lambda v: sorted(v)),
    "m1_slider": SettingSpec("m1", int, C.DEFAULT_M1, C.M1_MIN, C.M1_MAX),
    "delta_select": SettingSpec("delta", float, C.DEFAULT_DELTA, erlaubt=C.DELTA_WAHL),
    "n4_slider": SettingSpec("n4", int, C.DEFAULT_N4, C.N4_MIN, C.N4_MAX),
    "b4_slider": SettingSpec("b4", int, C.DEFAULT_B4, C.B4_MIN, C.B4_MAX),
    "m4_slider": SettingSpec("m4", int, C.DEFAULT_M4, C.M4_MIN, C.M4_MAX),
    "n5_slider": SettingSpec("n5", int, C.DEFAULT_N5, C.N5_MIN, C.N5_MAX),
    "d5_select": SettingSpec("d5", float, C.DEFAULT_D5, erlaubt=C.D5_WAHL),
    "m5_slider": SettingSpec("m5", int, C.DEFAULT_M5, C.M5_MIN, C.M5_MAX),
    "seed_input": SettingSpec("seed", int, C.DEFAULT_SEED, 0, C.SEED_MAX),
}
PRESET_KEYS = {"n1": "n1_slider", "dichten": "dichten_multi", "m1": "m1_slider", "delta": "delta_select", "n4": "n4_slider", "b4": "b4_slider", "m4": "m4_slider",
               "n5": "n5_slider", "d5": "d5_select", "m5": "m5_slider", "seed": "seed_input"}


def init_session_state_defaults():
    for state_key, spec in SETTING_SPECS.items():
        if state_key not in st.session_state:
            st.session_state[state_key] = list(spec.default) if isinstance(spec.default, list) else spec.default


def bounds(state_key):
    spec = SETTING_SPECS[state_key]
    return spec.lo, spec.hi


def _begrenze(spec, value):
    if spec.erlaubt is not None:
        return value if value in spec.erlaubt else None
    if isinstance(value, list):
        return value or None
    if spec.lo is not None:
        value = max(spec.lo, value)
    if spec.hi is not None:
        value = min(spec.hi, value)
    return value


def load_permalink_settings():
    """Einmal je Sitzung: Werte aus der Adresszeile übernehmen, auf die Reglergrenzen begrenzt (unbekannte Werte werden ignoriert)."""
    if "permalink_loaded" in st.session_state:
        return
    qp = st.query_params
    for state_key, spec in SETTING_SPECS.items():
        if spec.url_param in qp:
            try:
                value = spec.caster(qp[spec.url_param])
            except (ValueError, TypeError):
                continue
            value = _begrenze(spec, value)
            if value is not None:
                st.session_state[state_key] = value
    st.session_state["permalink_loaded"] = True


def sync_query_params(values):
    """`values`: {state_key: aktueller Wert}; die Adresszeile spiegelt die Konfiguration."""
    try:
        for state_key, value in values.items():
            st.query_params[SETTING_SPECS[state_key].url_param] = SETTING_SPECS[state_key].zu_text(value)
    except Exception:
        pass


def apply_preset(name):
    """Setzt jeden Regler; ein Regler ohne Eintrag im Preset bekommt seinen Standardwert (sonst passte die Hervorhebung nicht zum Fall)."""
    preset = C.PRESETS[name]
    for key, state_key in PRESET_KEYS.items():
        wert = preset.get(key, SETTING_SPECS[state_key].default)
        st.session_state[state_key] = list(wert) if isinstance(wert, list) else wert


def aktives_preset():
    """Name der Voreinstellung, deren Werte GENAU den aktuellen Einstellungen entsprechen, sonst None (zustandslos; Listen ohne Rücksicht auf die Reihenfolge)."""
    preset_key_of = {state_key: key for key, state_key in PRESET_KEYS.items()}
    for name, preset in C.PRESETS.items():
        if all(
            spec.gleich(st.session_state.get(state_key, spec.default), preset.get(preset_key_of.get(state_key), spec.default))
            for state_key, spec in SETTING_SPECS.items()
        ):
            return name
    return None


def sidebar_presets():
    """Schnellstart oben in der Seitenleiste; die aktive Voreinstellung ist hervorgehoben (`type="primary"`)."""
    if not C.PRESETS:
        return
    st.header("🎯 Schnellstart")
    st.caption("Ein Beispielszenario laden (setzt alle Regler):")
    aktiv = aktives_preset()
    for name in C.PRESETS:
        st.button(
            name, width="stretch", on_click=apply_preset, args=(name,), help=C.PRESET_HELP.get(name, ""), key=f"preset_{name}",
            type="primary" if aktiv == name else "secondary",
        )


def randomize_seed():
    st.session_state["seed_input"] = random.randint(0, C.SEED_MAX)
