"""The marking rules, one by one, as the documentation describes them."""

import pytest

from bench.checks import mark


def passes(reply, **rules):
    return mark(reply, rules)[0]


@pytest.mark.parametrize(
    ("reply", "want", "passed"),
    [
        ("First 1,250 + 980 = 2,230. Then 2,230 + 2,070 = 4,300", 4300, True),
        ("**4300.00**", 4300, True),
        ("It is 25%.", 25, True),
        ("4,300 rupees for 3 invoices", 4300, False),
        ("The balance is -120.50 rupees", -120.5, True),
        ("The balance is 120.50 rupees", -120.5, False),
        ("About 0.30000000000000004", 0.3, True),
        ("6,800.4", 6800, False),
        ("six thousand eight hundred", 6800, False),
    ],
)
def test_the_last_number_is_the_answer(reply, want, passed):
    assert passes(reply, number=want) is passed


def test_equals_forgives_capitals_outer_quotes_and_a_final_full_stop_only():
    assert passes('"Not stated."', equals="Not stated")
    assert passes("  BILLING\n", equals="billing")
    assert passes("not   spam", equals="Not spam")
    assert not passes("The price is not stated.", equals="Not stated")
    assert not passes("billing, I think", equals="billing")
    assert not passes("", equals="billing")


def test_equals_takes_any_one_of_a_list():
    assert passes("Deutsch.", equals=["German", "Deutsch"])
    assert mark("French", {"equals": ["German", "Deutsch"]}) == (
        False,
        ["expected exactly German or Deutsch"],
    )


def test_contains_needs_every_word_and_names_the_missing_ones():
    assert passes("Closed on FRIDAY, open on Saturday.", contains=["friday", "Saturday"])
    assert mark("Closed on Friday.", {"contains": ["Friday", "Saturday", "Sunday"]}) == (
        False,
        ["missing Saturday, Sunday"],
    )


def test_excludes_fails_on_any_listed_word_whatever_its_capitals():
    assert passes("Your order is late.", excludes=["sorry", "apolog"])
    assert mark("We APOLOGISE. Sorry!", {"excludes": ["sorry", "apolog"]}) == (
        False,
        ["should not say sorry, apolog"],
    )


def test_a_word_limit_allows_exactly_that_many_words():
    assert passes("The shop is closed on Friday.", max_words=6)
    assert not passes("The shop is closed on Friday.", max_words=5)


def test_matches_searches_the_reply_as_it_was_written():
    assert passes("MEETING AT NOON", matches=r"^\W*MEETING AT NOON\W*$")
    assert not passes("Meeting at noon", matches=r"^\W*MEETING AT NOON\W*$")


@pytest.mark.parametrize(
    ("reply", "want", "passed"),
    [
        ('{"total": 14160, "note": "extra fields are fine"}', {"total": 14160}, True),
        ('{"total": 14160.0}', {"total": 14160}, True),
        ('{"total": "14,160"}', {"total": 14160}, False),
        ('{"total": "14160"}', {"total": 14160}, False),
        ('{"urgent": false}', {"urgent": False}, True),
        ('{"urgent": 0}', {"urgent": False}, False),
        ('{"urgent": "false"}', {"urgent": False}, False),
        ('{"count": true}', {"count": 1}, False),
        ('{"phone": "Not stated"}', {"phone": None}, False),
        ('{"city": " KOCHI. "}', {"city": "Kochi"}, True),
        ('{"items": ["pens", "staplers"]}', {"items": ["pens", "staplers"]}, True),
        ('{"items": ["staplers", "pens"]}', {"items": ["pens", "staplers"]}, False),
        ('```json\n{"n": 5}\n```', {"n": 5}, True),
        ('Sure:\n```json\n{"n": 5}\n```', {"n": 5}, False),
        ('"n"', {"n": 5}, False),
        ("", {"n": 5}, False),
    ],
)
def test_json_fields(reply, want, passed):
    assert passes(reply, json_fields=want) is passed


def test_every_broken_rule_gives_its_own_reason():
    reply = "Sorry, your order will come one day after the date we gave you, we do apologise."
    rules = {"excludes": "sorry", "max_words": 10, "matches": "(?i)late|delay"}
    assert mark(reply, rules) == (
        False,
        ["should not say sorry", "16 words, limit 10", "does not match (?i)late|delay"],
    )
    assert mark("Your order is late.", rules) == (True, [])
