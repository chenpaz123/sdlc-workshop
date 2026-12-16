import itertools

import pytest

from poll.core import create_poll, percentages, tally, total_votes, vote, winners


def make_poll():
    return create_poll("Lunch?", ["Pizza", "Sushi", "Salad"])


def test_create_poll_starts_with_zero_votes():
    poll = make_poll()

    assert poll["question"] == "Lunch?"
    assert poll["options"] == ["Pizza", "Sushi", "Salad"]
    assert poll["votes"] == {"Pizza": 0, "Sushi": 0, "Salad": 0}


def test_create_poll_trims_whitespace_and_drops_blank_options():
    poll = create_poll("  Lunch?  ", [" Pizza ", "", "   ", "Sushi"])

    assert poll["question"] == "Lunch?"
    assert poll["options"] == ["Pizza", "Sushi"]


def test_create_poll_needs_a_question():
    with pytest.raises(ValueError, match="question"):
        create_poll("   ", ["Pizza", "Sushi"])


def test_create_poll_needs_two_options():
    with pytest.raises(ValueError, match="two options"):
        create_poll("Lunch?", ["Pizza", ""])


def test_create_poll_rejects_duplicate_options():
    with pytest.raises(ValueError, match="unique"):
        create_poll("Lunch?", ["Pizza", "Pizza"])


def test_vote_adds_one_vote_to_the_option():
    poll = vote(make_poll(), "Sushi")

    assert poll["votes"]["Sushi"] == 1
    assert poll["votes"]["Pizza"] == 0


def test_vote_leaves_the_original_poll_unchanged():
    original = make_poll()

    vote(original, "Pizza")

    assert original["votes"]["Pizza"] == 0


def test_vote_for_an_unknown_option_raises():
    with pytest.raises(ValueError, match="Unknown option"):
        vote(make_poll(), "Burgers")


def test_tally_keeps_the_order_options_were_created_in():
    poll = vote(vote(make_poll(), "Salad"), "Salad")

    assert tally(poll) == [("Pizza", 0), ("Sushi", 0), ("Salad", 2)]


def test_total_votes_counts_every_vote():
    poll = vote(vote(vote(make_poll(), "Pizza"), "Sushi"), "Pizza")

    assert total_votes(poll) == 3


def test_total_votes_is_zero_for_a_new_poll():
    assert total_votes(make_poll()) == 0


def with_votes(*counts):
    options = ["Pizza", "Sushi", "Salad"][: len(counts)]
    votes = dict(zip(options, counts, strict=True))
    return {"question": "Lunch?", "options": options, "votes": votes}


def test_percentages_give_the_missing_points_to_the_largest_remainders():
    assert percentages(with_votes(3, 2, 2)) == {"Pizza": 43, "Sushi": 29, "Salad": 28}


def test_percentages_break_equal_remainders_by_creation_order():
    assert percentages(with_votes(1, 1, 1)) == {"Pizza": 34, "Sushi": 33, "Salad": 33}


def test_percentages_always_add_up_to_100_once_there_is_a_vote():
    for counts in itertools.product(range(7), repeat=3):
        if any(counts):
            assert sum(percentages(with_votes(*counts)).values()) == 100, counts


def test_percentages_are_all_zero_without_votes():
    assert percentages(make_poll()) == {"Pizza": 0, "Sushi": 0, "Salad": 0}


def test_percentages_leave_the_poll_unchanged():
    poll = with_votes(2, 2, 3)

    percentages(poll)

    assert poll == with_votes(2, 2, 3)


def test_winners_is_the_single_leader():
    assert winners(with_votes(1, 3, 2)) == ["Sushi"]


def test_winners_include_every_option_tied_for_the_lead():
    assert winners(with_votes(3, 3, 1)) == ["Pizza", "Sushi"]


def test_winners_are_decided_by_votes_not_rounded_share():
    assert winners(with_votes(1, 1, 1)) == ["Pizza", "Sushi", "Salad"]


def test_winners_is_empty_without_votes():
    assert winners(make_poll()) == []


def test_winners_leaves_the_poll_unchanged():
    poll = with_votes(1, 3, 3)

    winners(poll)

    assert poll == with_votes(1, 3, 3)


def test_percentages_favor_the_largest_remainder_over_creation_order():
    assert percentages(with_votes(2, 2, 3)) == {"Pizza": 29, "Sushi": 28, "Salad": 43}


def test_percentages_see_equal_remainders_across_different_counts():
    assert percentages(with_votes(1, 1, 4)) == {"Pizza": 17, "Sushi": 17, "Salad": 66}


def test_winners_skip_an_option_that_only_rounds_to_the_leaders_share():
    assert winners(with_votes(101, 100)) == ["Pizza"]
