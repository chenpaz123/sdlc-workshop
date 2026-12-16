# Spec: Percentages and a winner

Status: Approved (2026-12-16)

## Objective

Show each option's share of the vote and mark the winner, so anyone watching the poll can see
at a glance what leads and by how much.

## Scope

In scope:
- A results list under the existing bar chart, one line per option: name, whole-number
  percentage, vote count, and 🏆 on the leader(s).
- Share and winner logic as pure functions in `poll/core.py`; `app.py` only renders.
- Tests in `tests/test_core.py` (written first) and wiring checks in `tests/test_app.py`.
- The poll question and the vote buttons show user text as typed, not as Markdown.

Out of scope:
- Changing the bar chart
- Sorting results by votes
- Decimal percentages
- Closing a poll, auto-refresh
- Changing the `poll.json` format
- Changing the existing `N votes so far` caption

## Success criteria

1. Given votes 3, 2, 2, when the shares are computed, then they are 43, 29, 28.
2. Given any poll with at least one vote, the shares are whole numbers that add up to exactly 100.
3. Given votes 1, 1, 1, the shares are 34, 33, 33: the extra point goes to the option created first.
4. Given a single option with the most votes, only that option is marked as a winner.
5. Given votes 3, 3, 1, both options with 3 votes are marked as winners.
6. Given a poll with no votes, every share is 0 and no option is a winner.
7. Results are listed in the order the options were created.
8. In the app, each option has a line such as `🏆 Pizza: 43% (3 votes)`; one vote reads `1 vote`.
9. The new core functions do not mutate the poll.
10. `uv run python -m pytest -q` and `uv run python -m ruff check .` both pass.
11. Given a question or option containing Markdown (emphasis, link, image), `$` or an emoji
    shortcode such as `:smile:`, or a bare web or e-mail address, the question and vote buttons show it as typed, and voting
    for it still records the vote under the original option.

## Edge cases and decisions

| Case | Decision | Why |
|---|---|---|
| Rounding does not add up to 100 | Largest remainder: round every share down, then give the missing points to the largest remainders | Shares must always total 100 |
| Equal remainders | The option created first gets the point, so equal vote counts can show different percentages | Fixed and predictable; whole numbers cannot give both a total of 100 and always-equal shares |
| Who wins | Decided by vote count, never by the rounded percentage | Rounding must not affect the winner |
| Tie for the lead | Every leading option gets 🏆 | There is no single winner |
| Zero votes | All options show 0%, no 🏆; the only case where the total is not 100 | There is nothing to share out |
| Question or option containing Markdown, such as `*Pizza*` | Shown as typed everywhere: results, vote buttons, question; `poll.json` keeps the original text | User input must not render links or external images; added 2026-12-16 after the plan review |

## Open questions

- None.

## Decisions

- No ADR: the rounding trade-off is recorded in the table above.
