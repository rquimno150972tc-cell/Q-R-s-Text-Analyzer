#Does not count digit numbers
#Does not count words that have no space or are too far in between(must be a logical word)
#Does count special symbols
#Try inputing different languages
#Ignore roman numbers
#Try to highlight mispelling
#Try to count paragraphs
#Do not count emojis and curse words

import streamlit as st
import re
import pandas as pd
from collections import Counter
from spellchecker import SpellChecker

st.set_page_config(page_title = "Q&R Text Analyzer",page_icon = "📝", layout = "wide", initial_sidebar_state = "expanded")

st.title("WELCOME TO TEXT ANALYZER")
st.subheader("")
st.text_input("Enter text here.")
st.warning("Please refresh if this appears")

