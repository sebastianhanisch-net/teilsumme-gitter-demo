"""Kopier-Test: `tsg_rng.py` und `tsg_dp.py` sind byte-gleiche Kopien der Module von Stück 1 (`rsk_rng.py`, `rsk_dp.py`; nur der Präfix ist ersetzt).

Die Prüfsummen (SHA-256 der Datei mit `tsg_` zurück zu `rsk_`) und die Werte stammen aus `MODULE_BEREIT.txt` bzw. `rucksack-core-demo/tests/test_gemeinsame_module.py`;
sie sind hier eingefroren. Wer eine Kopie ändert, bricht diesen Test."""

import hashlib

import pytest

import tsg_dp
import tsg_rng

RNG_SHA256 = "c3ae6658557903202bbf2d575a7d320e85740b112de796b7e6c526a4138e8547"
DP_SHA256 = "581e28398374532a3ed36db3e894e6a83512b7012c95bd95431b6644d247ba42"
VORLAGE_SHA256 = "d69b2b2fd67c1234cc0d79249676a662a2189d02803eea7d2edfb04b7a505a3f"
TRENNER = "\n\n# " + "-" * 117 + "\n# Ergänzungen der Rucksack-Familie"


def _roh(modul):
    with open(modul.__file__, "rb") as fh:
        return fh.read()


def test_rng_ist_byte_gleiche_kopie():
    roh = _roh(tsg_rng)
    assert b"\r" not in roh
    assert hashlib.sha256(roh.replace(b"tsg_", b"rsk_")).hexdigest() == RNG_SHA256


def test_dp_ist_byte_gleiche_kopie():
    roh = _roh(tsg_dp)
    assert b"\r" not in roh
    assert hashlib.sha256(roh.replace(b"tsg_", b"rsk_")).hexdigest() == DP_SHA256


def test_vorlage_oberhalb_der_trennlinie_unveraendert():
    text = _roh(tsg_rng).decode("utf-8")
    assert TRENNER in text
    assert hashlib.sha256(text.split(TRENNER, 1)[0].encode("utf-8")).hexdigest() == VORLAGE_SHA256


def test_splitmix64_bekannte_folge_zum_zufalls_seed_null():
    r = tsg_rng.SplitMix64(0)
    assert [r.next_u64() for _ in range(3)] == [0xE220A8397B1DCDAF, 0x6E789E6AA1B965F4, 0x06C45D188009454F]


def test_random_anker_bitgleich():
    r = tsg_rng.SplitMix64(42)
    assert [r.random().hex() for _ in range(2)] == ["0x1.7bae644c5fd6dp-1", "0x1.477f199d93378p-3"]


def test_eingefrorene_werte_der_ergaenzungen():
    assert tsg_rng.SplitMix64(0).next_u64() == 16294208416658607535
    assert tsg_rng.mix_seed(1, 2, 3) == 18257785809785240901
    assert tsg_rng.mix_seed(51000, 20, 20, 0) == 17025858816996470170
    assert tsg_rng.rand_bits(tsg_rng.SplitMix64(7), 40) == 980748996055
    assert tsg_rng.rand_bits(tsg_rng.SplitMix64(7), 130) == 1026559861361422220608656650738297022978


def test_dp_eingefrorene_werte():
    w = [11, 21, 23, 29, 36, 44, 53, 55]
    p = [x + 10 for x in w]
    assert tsg_dp.dp_wert(w, p, 136) == 185
    assert tsg_dp.dp_knapsack(w, p, 136) == (185, 1096)
    assert tsg_dp.zellen(8, 136) == 1096


@pytest.mark.parametrize("zahlen,ziel,erreichbar", [([3, 5, 9], 8, True), ([3, 5, 9], 7, False), ([4, 4], 4, True), ([], 0, True)])
def test_dp_als_pruefer_der_teilsumme(zahlen, ziel, erreichbar):
    """Teilsumme als Rucksack mit Wert = Gewicht: die beste Füllung der Kapazität s ist s genau dann, wenn eine Lösung existiert."""
    assert (tsg_dp.knap01(zahlen, zahlen, ziel) == ziel) is erreichbar
