import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from agent.measure_parser import parse_measure


def test_simple_unit():
    assert parse_measure("1 tbsp") == (1.0, "tbsp")
    assert parse_measure("250ml") == (250.0, "ml")


def test_fractions():
    assert parse_measure("1/2 cup") == (0.5, "cup")
    assert parse_measure("1 1/2 cups") == (1.5, "cup")


def test_bare_number_defaults_to_each():
    assert parse_measure("2") == (2.0, "each")
    assert parse_measure("3") == (3.0, "each")


def test_descriptive_text_defaults_to_one_each():
    assert parse_measure("to taste") == (1.0, "each")
    assert parse_measure("") == (1.0, "each")
    assert parse_measure(None) == (1.0, "each")


def test_container_words_with_explicit_count():
    assert parse_measure("2 tins") == (2.0, "can")
    assert parse_measure("1 jar") == (1.0, "jar")
    assert parse_measure("3 cans") == (3.0, "can")
    assert parse_measure("2 packets") == (2.0, "packet")


def test_container_size_is_not_misread_as_count():
    # Regression: "400g tin" means ONE tin sized 400g, not 400 tins.
    assert parse_measure("400g tin") == (1.0, "can")


def test_short_unit_letters_dont_match_inside_words():
    # Regression: "g" and "l" were matching as substrings inside
    # "large" and "cloves" before word-boundary matching was added.
    assert parse_measure("2 cloves") == (2.0, "clove")
    assert parse_measure("1 large") == (1.0, "each")
    assert parse_measure("1 kg") == (1.0, "kg")
