"""The first tests need nothing. The table tests need LINGUABASE_DATA pointing at a full download.

    python -m pytest python/tests
"""
import os

import pytest

import linguabase as lb

tables = pytest.mark.skipif(not os.environ.get("LINGUABASE_DATA"), reason="set LINGUABASE_DATA to a download")


def test_related_from_the_package():
    cold = lb.related("cold")
    assert len(cold) == 30 and cold[:3] == ["snow", "ice cold", "frostbite"]
    assert lb.related("cold", 2) == ["snow", "ice cold"]
    assert lb.related("Cold") == cold            # falls back to lowercase
    assert lb.related("zzzznotaword") == []
    assert "stargazing" in lb.related("night sky")
    assert len(lb.words()) == 99555


def test_rank_from_the_package():
    assert lb.rank("the") == 1
    assert lb.rank("night sky") == 5648
    assert lb.rank("zzzznotaword") is None


def test_load(tmp_path):
    f = tmp_path / "mine.txt"
    f.write_text("cold,hot,warm\nsun,moon\n", encoding="utf-8")
    assert lb.load(f) == 2
    assert lb.related("cold") == ["hot", "warm"]
    assert lb.load() == 99555
    assert len(lb.related("cold")) == 30


@tables
def test_related_from_the_tables():
    words = lb.related("elephant", tier="core")
    assert words[:3] == ["tusk", "pachyderm", "trunk"] and len(words) == 125
    assert lb.related("elephant", 5, tier="full") == words[:5]


@tables
def test_familiarity():
    f = lb.familiarity("elephant")
    assert f["rank"] == 1461 and f["in_core"] and 0.99 < f["score"] <= 1
    assert lb.familiarity("zzzznotaword") is None


@tables
def test_opposites_and_senses():
    o = lb.opposites("cold")
    assert ("hot", 7) in o["temperature"] and len(o) == 6
    assert "circus" in lb.senses("elephant")
    assert lb.related_by_sense("crane").keys() == {"bird", "machine", "neck", "origami"}


@tables
def test_text():
    assert lb.definition("elephant").startswith("An elephant is")
    c = lb.clues("key")
    assert c["W1"] == "Crucial" and not c["FIG"].endswith("*")
    assert lb.family("bridge")[0] == "bridges"
    assert lb.scores("elephant")["content_rating"] == "G"


def test_errors():
    with pytest.raises(ValueError):
        lb.path("nope")
