"""A smoke test of the Streamlit view. Logic is tested in test_core.py; this only checks
that the UI is wired to it."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from poll import store

APP = str(Path(__file__).resolve().parent.parent / "app.py")


@pytest.fixture(autouse=True)
def poll_file(tmp_path, monkeypatch):
    monkeypatch.setattr(store, "DEFAULT_PATH", tmp_path / "poll.json")


def run_app():
    return AppTest.from_file(APP, default_timeout=30).run()


def test_create_a_poll_then_vote():
    app = run_app()
    app.text_input[0].input("Lunch?")
    app.text_area[0].input("Sushi\nPizza")
    app.button[0].click().run()

    assert app.subheader[0].value == "Lunch\\?"

    app.radio[0].set_value("Sushi")
    app.button[0].click().run()

    assert store.load()["votes"] == {"Pizza": 0, "Sushi": 1}
    assert "1 votes so far" in app.caption[0].value
    assert [line.value for line in app.text] == [
        "🏆 \u2068Sushi\u2069: 100% (1 vote)",
        "\u2068Pizza\u2069: 0% (0 votes)",
    ]


def test_question_and_vote_buttons_show_user_text_as_typed():
    option = "[Pizza](http://x.io)"
    app = run_app()
    app.text_input[0].input("*Lunch* at www.a.io?")
    app.text_area[0].input(f"{option}\n:smile: $5 a@b")
    app.button[0].click().run()

    # "\u200b" is a zero-width space: it stops bare addresses and shortcodes from rendering.
    assert app.subheader[0].value == "\\*Lunch\\* at www\u200b\\.\u200ba\\.\u200bio\\?"
    assert app.radio[0].options == [
        "\\[Pizza\\]\\(http\\:\u200b\\/\\/x\\.\u200bio\\)",
        "\\:\u200bsmile\\:\u200b \\$5 a\\@\u200bb",
    ]

    app.radio[0].set_value(option)
    app.button[0].click().run()

    assert store.load()["votes"] == {option: 1, ":smile: $5 a@b": 0}


def test_vote_labels_keep_arrows_as_typed_and_stay_distinct():
    app = run_app()
    app.text_input[0].input("Q")
    app.text_area[0].input("a -> b\nwww.\nwww\u200b.\n<- ~= WWW.A")
    app.button[0].click().run()

    arrow, plain_dot, hidden_space, mixed = app.radio[0].options
    assert arrow == "a \\-\u200b\\>\u200b b"
    assert plain_dot != hidden_space
    assert mixed == "\\<\u200b\\-\u200b \\~\u200b\\= WWW\u200b\\.\u200bA"


def test_results_list_shows_names_as_typed_in_creation_order_with_every_leader_marked():
    options = ["Sushi", "*Pizza*", "Salad"]
    votes = dict(zip(options, [2, 3, 3], strict=True))
    store.save({"question": "Lunch?", "options": options, "votes": votes})

    app = run_app()

    assert [line.value for line in app.text] == [
        "\u2068Sushi\u2069: 25% (2 votes)",
        "🏆 \u2068*Pizza*\u2069: 38% (3 votes)",
        "🏆 \u2068Salad\u2069: 37% (3 votes)",
    ]


def test_vote_labels_escape_images_underscores_and_code():
    app = run_app()
    app.text_input[0].input("Q")
    app.text_area[0].input("![x](y)\n_a_ `b`")
    app.button[0].click().run()

    assert app.radio[0].options == ["\\!\\[x\\]\\(y\\)", "\\_a\\_ \\`b\\`"]


def test_invalid_poll_shows_an_error():
    app = run_app()
    app.text_input[0].input("Lunch?")
    app.text_area[0].input("Pizza")
    app.button[0].click().run()

    assert "two options" in app.error[0].value
    assert store.load() is None
