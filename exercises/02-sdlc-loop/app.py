"""Streamlit view. Keep it thin: load state, call poll.core, render."""

import re

import pandas as pd
import streamlit as st

from poll import store
from poll.core import create_poll, percentages, tally, total_votes, vote, winners


def plain(text: str) -> str:
    """Make Streamlit's Markdown labels and headings show user text as typed."""
    escaped = re.sub(r"([!-/:-@\[-`{-~])", r"\\\1", text)  # every ASCII punctuation mark
    # A zero-width space stops what escaping cannot: bare web and e-mail addresses, and arrows
    # or dashes such as -> -- >=. Keeping typed ones before "www." keeps labels distinct.
    return re.sub(r"((?i:www)\u200b*(?=\\\.)|\\[:.@<>~-])", "\\1\u200b", escaped)


st.set_page_config(page_title="Live Poll", page_icon="🗳️")
st.title("🗳️ Live Poll")

poll = store.load()

if poll is None:
    st.subheader("Create a poll")
    with st.form("create"):
        question = st.text_input("Question")
        options_text = st.text_area("Options, one per line")
        submitted = st.form_submit_button("Create poll")
    if submitted:
        try:
            store.save(create_poll(question, options_text.splitlines()))
        except ValueError as err:
            st.error(str(err))
        else:
            st.rerun()
    st.stop()

st.subheader(plain(poll["question"]))

with st.form("vote"):
    choice = st.radio("Your vote", poll["options"], format_func=plain)
    if st.form_submit_button("Vote"):
        store.save(vote(poll, choice))
        st.rerun()

results = pd.DataFrame(tally(poll), columns=["Option", "Votes"]).set_index("Option")
st.bar_chart(results)
shares = percentages(poll)
leaders = winners(poll)
for option, count in tally(poll):
    trophy = "🏆 " if option in leaders else ""
    noun = "vote" if count == 1 else "votes"
    # st.text: option names are user input and must not be parsed as Markdown.
    # U+2068/U+2069 isolate the name's direction, so a Hebrew name stays before its share.
    st.text(f"{trophy}\u2068{option}\u2069: {shares[option]}% ({count} {noun})")
st.caption(f"{total_votes(poll)} votes so far")

if st.button("Reset poll"):
    store.clear()
    st.rerun()
