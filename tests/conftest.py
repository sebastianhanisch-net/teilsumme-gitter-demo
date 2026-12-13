"""Gemeinsame Fixtures: die Handbeispiel-Instanz, an der jede Einheit von Hand geprüft wird (DEMO-PLAYBOOK §1b)."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))


@pytest.fixture
def hand():
    """Handbeispiel: Zahlen 31, 26, 72, 111, 17, 51, 127, 226 mit Ziel 524 (genau eine Lösung: 31 + 72 + 17 + 51 + 127 + 226)."""
    return [31, 26, 72, 111, 17, 51, 127, 226], 524
