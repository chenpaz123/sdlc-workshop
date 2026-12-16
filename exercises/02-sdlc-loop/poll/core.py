"""Poll logic as plain functions over plain data.

Nothing here touches files or Streamlit. That's what makes it easy to test: every
function takes a poll and returns a value or a new poll.
"""

from __future__ import annotations

from typing import TypedDict


class Poll(TypedDict):
    question: str
    options: list[str]
    votes: dict[str, int]


def create_poll(question: str, options: list[str]) -> Poll:
    """Return a new poll with zero votes. Surrounding whitespace and blank options are dropped."""
    question = question.strip()
    cleaned = [option.strip() for option in options if option.strip()]
    if not question:
        raise ValueError("A poll needs a question.")
    if len(cleaned) < 2:
        raise ValueError("A poll needs at least two options.")
    if len(set(cleaned)) != len(cleaned):
        raise ValueError("Options must be unique.")
    return {"question": question, "options": cleaned, "votes": {option: 0 for option in cleaned}}


def vote(poll: Poll, option: str) -> Poll:
    """Return a copy of the poll with one more vote for `option`."""
    if option not in poll["votes"]:
        raise ValueError(f"Unknown option: {option!r}")
    votes = {**poll["votes"], option: poll["votes"][option] + 1}
    return {**poll, "votes": votes}


def tally(poll: Poll) -> list[tuple[str, int]]:
    """Vote counts per option, in the order the options were created."""
    return [(option, poll["votes"][option]) for option in poll["options"]]


def percentages(poll: Poll) -> dict[str, int]:
    """Whole-number share per option, summing to 100 (all zeros without votes).

    Largest remainder; equal remainders go to the option created first.
    """
    total = total_votes(poll)
    if not total:
        return dict.fromkeys(poll["options"], 0)
    # Integer remainders, so equal shares compare exactly.
    parts = {option: divmod(poll["votes"][option] * 100, total) for option in poll["options"]}
    shares = {option: whole for option, (whole, _) in parts.items()}
    by_remainder = sorted(poll["options"], key=lambda option: -parts[option][1])
    for option in by_remainder[: 100 - sum(shares.values())]:
        shares[option] += 1
    return shares


def winners(poll: Poll) -> list[str]:
    """Options with the most votes, in creation order. Nobody wins without a vote."""
    top = max(poll["votes"].values())
    return [option for option in poll["options"] if top and poll["votes"][option] == top]


def total_votes(poll: Poll) -> int:
    return sum(poll["votes"].values())
