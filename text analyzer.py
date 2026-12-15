#Does not count digit numbers
#Does not count words that have no space or are too far in between(must be a logical word)
#Does count special symbols
#Try inputing different languages
#Ignore roman numbers
#Try to highlight mispelling
#Try to count paragraphs
#Do not count emojis and curse words

import streamlit as st
import pandas as pd

#Might use:
#import re
#from collections import Counter
#from spellchecker import SpellChecker

st.set_page_config(page_title = "Q&R Text Analyzer",page_icon = "📝", layout = "wide", initial_sidebar_state = "expanded")

#hide deploy funtion and tab group that is in streamlit
hide_streamlit_style = """
  <style>
  #MainMenu {visibility: hidden;}
  footer {visibility: hidden;}
  header {visibility: hidden;}
  </style>
"""


st.sidebar.header("Text Settings⚙️")

#MIGHT ADD LANGUAGE SELECTION AND HOW MANY CHARACTERS IN A WORD WOULD BE INCLUDED IN THE COUNT

st.sidebar.markdown("---")
st.sidebar.markdown("""
**Counting Rules:**
""")



st.title("WELCOME TO TEXT ANALYZER")
st.subheader("Analyzer text metric count, frequency of words and spelling with different language")

#large area for user input incase of paragraphs
text_input = st.text_area(
  "Enter/paste text here.",
  height=200,
  placeholder="Type or paste sentences or paragraphs here...(e.g., Greetings to all of you! Today, I would like to share a few words.)" 
)
st.markdown(hide_streamlit_style, unsafe_allow_html=True)

#Information for the user to recieve results
#More will be added to this.
if not text_input.strip():
  st.info("Enter or paste your text above to generate statistics and charts.")
  st.stop()

#if text analyzer is not funtioning correctly.
st.warning("Please refresh if this appears")
