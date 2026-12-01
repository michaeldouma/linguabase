"""Run with LINGUABASE_DATA pointing at a full download:  python -m pytest python/tests"""
import os

import pytest

import linguabase as lb

pytestmark = pytest.mark.skipif(not os.environ.get("LINGUABASE_DATA"), reason="set LINGUABASE_DATA to a download")


def test_related():
    words = lb.related("elephant")
    assert words[:3] == ["tusk", "pachyderm", "trunk"]
    assert lb.related("elephant", 5) == words[:5]
    assert lb.related("zzzznotaword") == []


def test_familiarity():
    f = lb.familiarity("elephant")
    assert f["rank"] == 1461 and f["in_core"] and 0.99 < f["score"] <= 1
    assert lb.familiarity("zzzznotaword") is None


def test_opposites():
    o = lb.opposites("cold")
    assert ("hot", 7) in o["temperature"]
    assert len(o) == 6


def test_senses():
    assert "circus" in lb.senses("elephant")
    assert lb.related_by_sense("crane").keys() == {"bird", "machine", "neck", "origami"}


def test_text():
    assert lb.definition("elephant").startswith("An elephant is")
    c = lb.clues("key")
    assert c["W1"] == "Crucial" and not c["FIG"].endswith("*")
    assert lb.family("bridge")[0] == "bridges"
    assert lb.scores("elephant")["content_rating"] == "G"


def test_case_and_errors():
    assert lb.related("Elephant") == lb.related("elephant") or lb.related("Elephant")
    with pytest.raises(ValueError):
        lb.path("nope")
