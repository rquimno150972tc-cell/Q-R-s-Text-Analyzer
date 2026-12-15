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
from spellchecker import SpellChecker
import re
import emoji
# Might use:
# from collections import Counter

st.set_page_config(
    page_title="Q&R Text Analyzer",
    page_icon="📝",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Hide deploy function and tab group in Streamlit and Customize text area focus color to purple/violet
hide_streamlit_style = """
<style>
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}

/* Keep ONLY the reopen sidebar arrow visible since I found out I couldnt open the sidebar after closing it*/
[data-testid="stExpandSidebarButton"] {
    visibility: visible !important;
}

/* Purple/Violet text area focus border */
.stTextArea textarea:focus {
    border: 2px solid #8A2BE2 !important;
    box-shadow: 0 0 0 2px rgba(138, 43, 226, 0.20) !important;
    outline: none !important;
}

/* Purple/Violet typing cursor */
.stTextArea textarea {
    caret-color: #8A2BE2 !important;
}
</style>
"""

st.markdown(hide_streamlit_style, unsafe_allow_html=True)


#to be used by the code or for excluding in count

#ignores curse words
CURSE_WORDS = {"damn", "hell", "crap", "shit", "fuck", "bitch", "asshole", "bastard"}

#knows how to ignore numbers like IV or XXI
ROMAN_NUMERAL_PATTERN = re.compile(
    r"^(?=[MDCLXVI])M{0,4}(CM|CD|D?C{0,3})(XC|XL|L?X{0,3})(IX|IV|V?I{0,3})$",
    re.IGNORECASE
)

# for words like don't or well-being.
WORD_PATTERN = re.compile(r"^[^\W\d_]+(?:['’-][^\W\d_]+)*$", re.UNICODE)


@st.cache_resource
def get_spellchecker(lang_code):
    return SpellChecker(language=lang_code)

# Sidebar Settings
# Might add maximum word length THAT is selected to be included in the count word in settings

st.sidebar.header("Text Settings⚙️")
lang_options = {
    "English": "en",
    "Tagalog": "tl",
    "Spanish": "es",
    "French": "fr",
    "German": "de",
    "Portuguese": "pt",
    "Italian": "it",
    "Russian": "ru"
}
selected_lang = st.sidebar.selectbox("Spellcheck Language", list(lang_options.keys()))

#temporary addition for now.
max_word_len = st.sidebar.slider("Max logical word length", 15, 45, 25)

st.sidebar.markdown("---")

#The notes in the first comments will be applied in the rules
st.sidebar.markdown("""
**Counting Rules:**
* **Words:** Ignores numbers, Roman numerals, emojis, curse words, and words without spaces. Supports multiple languages.
* **Characters:** Counts letters and special symbols (excludes spaces and emojis).
* **Sentences:** Splits by `.`, `!`, `?`, or CJK terminators (`。`, `！`, `？`).
* **Paragraphs:** Counts non-empty texts separated by line breaks when pressing enter.
""")



# Main interface
st.title("WELCOME TO TEXT ANALYZER")

st.subheader(
    "Analyze text metrics, word frequency, and spelling with different languages"
)


# Text Input Form
with st.form(key="text_analyzer_form"):

    text_input = st.text_area(
        "Enter or paste your text below:",
        height=200,
        placeholder="Type or paste sentences or paragraphs here... (e.g., Greetings to all of you! Today, I would like to share a few words.)"
    )

    analyze_button = st.form_submit_button(
        "🔍 Analyze Text",
        use_container_width=True
    )


# Empty text warning
if not analyze_button:
    st.info(
        "Enter or paste your text above to generate statistics and charts."
    )
    st.stop()

if not text_input.strip():
    st.error("Cannot analyze empty space. Please enter some text first.")
    st.stop()


# counting and excluding nata...
#Logic is not logicing(for checking the spelling of words))
spell = get_spellchecker(lang_options[selected_lang])

#remove emojis so they aren't counted as symbols or words
text_no_emoji = emoji.replace_emoji(text_input, replace="")




