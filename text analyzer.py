#Does not count digit numbers
#Does not count words that have no space or are too far in between(must be a logical word)
#Does count special symbols
#Try inputing different languages
#Ignore roman numbers
#Try to highlight mispelling
#Try to count paragraphs
#Do not count emojis and curse words
#(if the language is not on the available spellcheck langauge,  give a warning)
#auto detects different language when the user inputs a language (optional)


import streamlit as st
import pandas as pd
from spellchecker import SpellChecker
from docx import Document
from pypdf import PdfReader
import re
import emoji
from collections import Counter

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

/* Keep ONLY the reopen sidebar arrow visible */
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


# To be used by the code or for excluding in count

# Ignores curse words
CURSE_WORDS = {
    "damn", "hell", "crap", "shit",
    "fuck", "bitch", "asshole", "bastard"
}

# Knows how to ignore numbers like IV or XXI
ROMAN_NUMERAL_PATTERN = re.compile(
    r"^(?=[MDCLXVI])M{0,4}(CM|CD|D?C{0,3})(XC|XL|L?X{0,3})(IX|IV|V?I{0,3})$",
    re.IGNORECASE
)

# For words like don't or well-being.
WORD_PATTERN = re.compile(
    r"^[^\W\d_]+(?:['’-][^\W\d_]+)*$",
    re.UNICODE
)


@st.cache_resource
def get_spellchecker(lang_code):
    return SpellChecker(language=lang_code)


# Sidebar Settings
# Might add maximum word length THAT is selected to be included in the count word in settings

st.sidebar.header("Text Settings⚙️")

lang_options = {
    "English": "en",

    "Spanish": "es",

    "French": "fr",

    "German": "de",

    "Portuguese": "pt",

    "Italian": "it",
    
    "Russian": "ru"
}

selected_lang = st.sidebar.selectbox(
    "Spellcheck Language",
    list(lang_options.keys())
)

# Temporary addition for now.
max_word_len = st.sidebar.slider(
    "Max logical word length",
    15, 45, 25
)

st.sidebar.markdown("---")

# The notes in the first comments will be applied in the rules
st.sidebar.markdown("""
**Counting Rules:**

* **Words:** Ignores numbers, Roman numerals, emojis, curse words, and words without spaces. Supports multiple languages.
* **Characters:** Counts letters and special symbols (excludes spaces and emojis).
* **Sentences:** Splits by `.`, `!`, `?`, or CJK terminators (`。`, `！`, `？`).
* **Paragraphs:** Counts non-empty texts separated by line breaks when pressing enter.
* **File Upload:** Supports TXT, CSV, DOCX, and PDF files.
""")


# Main interface
st.title("WELCOME TO TEXT ANALYZER")

st.subheader(
    "Analyze text metrics, word frequency, and spelling with different languages"
)


st.markdown("### ✏️ Enter Text or Upload a File")

with st.form(key="text_analyzer_form"):

    text_input = st.text_area(
        "Enter or paste your text below:",
        height=200,
        placeholder="Type or paste sentences or paragraphs here... (e.g., Greetings to all of you! Today, I would like to share a few words.)"
    )


    
#added file uploading for txt,csv,docx,pdf
    uploaded_file = st.file_uploader(
        "Or upload a TXT, CSV, DOCX, or PDF file:",
        type=["txt", "csv", "docx", "pdf"],
        accept_multiple_files=False
    )

    analyze_button = st.form_submit_button(
        "🔍 Analyze Text",
        use_container_width=True
    )


if not analyze_button:

    st.info(
        "Enter or paste your text above, or upload a TXT, CSV, DOCX, or PDF file, "
        "to generate statistics and charts."
    )

    st.stop()


# Use uploaded file text, otherwise use typed text
final_text = text_input

if uploaded_file is not None:

    # Warn immediately if the uploaded file is 0 bytes
    if uploaded_file.size == 0:
        st.warning(
            f"The uploaded file '{uploaded_file.name}' is empty. Please upload a file with text."
        )
        st.stop()

    try:
        file_name_lower = uploaded_file.name.lower()

        # Read TXT file
        if file_name_lower.endswith(".txt"):

            final_text = uploaded_file.getvalue().decode(
                "utf-8-sig",
                errors="replace"
            )

        # Read CSV file
        elif file_name_lower.endswith(".csv"):

            try:
                dataframe = pd.read_csv(
                    uploaded_file,
                    dtype=str,
                    keep_default_na=False,
                    encoding="utf-8-sig"
                )

                # Combine CSV contents into readable text
                final_text = "\n".join(
                    " ".join(row)
                    for row in dataframe.values.tolist()
                )
            except pd.errors.EmptyDataError:
                final_text = ""

        # Read DOCX (Word) file
        elif file_name_lower.endswith(".docx"):

            doc = Document(uploaded_file)
            final_text = "\n".join(
                para.text for para in doc.paragraphs
            )

        # Read PDF file
        elif file_name_lower.endswith(".pdf"):

            reader = PdfReader(uploaded_file)
            final_text = "\n".join(
                page.extract_text() or "" for page in reader.pages
            )

        # Warn if the file has no readable text (only spaces, empty lines, or scanned images)
        if not final_text.strip():
            st.warning(
                f"The uploaded file '{uploaded_file.name}' contains no readable text. Please upload a non-empty file."
            )
            st.stop()

        st.success(
            f"Successfully loaded: {uploaded_file.name}"
        )

    except Exception as e:

        st.error(f"Unable to read file: {e}")
        st.stop()


if not final_text.strip():

    st.error(
        "Cannot analyze empty space. Please enter some text or upload a valid file first."
    )

    st.stop()


# Counting and excluding
# Logic for checking spelling of words

spell = get_spellchecker(lang_options[selected_lang])

#remove emojis so they aren't counted as symbols or words
text_no_emoji = emoji.replace_emoji(
    final_text,
    replace=""
)

#paragraph count
paragraphs = [p.strip() for p in text_no_emoji.splitlines() if p.strip()]
paragraph_count = len(paragraphs)

#sentence count
sentences = [s.strip() for s in re.split(r'[.!?。！？]+', text_no_emoji) if s.strip()]
sentence_count = len(sentences)

#character and special symbol counts
char_count = sum(1 for ch in text_no_emoji if not ch.isspace())
special_symbol_count = sum(1 for ch in text_no_emoji if not ch.isalnum() and not ch.isspace())

#filter words
raw_tokens = text_no_emoji.split()
valid_words = []
misspelled_words = set()
highlighted_tokens = []

for token in raw_tokens:
    cleaned = re.sub(r'^[^\w]+|[^\w]+$', '', token, flags=re.UNICODE)
    lower_word = cleaned.lower()

    has_digits = any(ch.isdigit() for ch in cleaned)
    is_roman = bool(ROMAN_NUMERAL_PATTERN.match(cleaned)) and cleaned.isupper()
    is_curse = lower_word in CURSE_WORDS
    is_logical_word = (
        bool(WORD_PATTERN.match(cleaned))
        and 1 <= len(cleaned) <= max_word_len
        and not has_digits
        and not is_roman
        and not is_curse
    )

    if is_logical_word:
        valid_words.append(lower_word)
        if cleaned.isalpha() and lower_word in spell.unknown([lower_word]):
            misspelled_words.add(lower_word)
            highlighted_tokens.append(f":red-background[**{token}**]")
        else:
            highlighted_tokens.append(token)
    else:
        highlighted_tokens.append(token)

word_count = len(valid_words)

#metrics
st.markdown("### Text Statistics Summary")
col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Word Count", word_count)
col2.metric("Character Count", char_count)
col3.metric("Special Symbols", special_symbol_count)
col4.metric("Sentence Count", sentence_count)
col5.metric("Paragraph Count", paragraph_count)

st.markdown("---")

#bar chart & spelling highlights
left_col, right_col = st.columns([1.2, 1])

with left_col:
    st.subheader("Top 5 Most Frequent Words")
    if valid_words:
        word_counts = Counter(valid_words).most_common(5)
        df_freq = pd.DataFrame(word_counts, columns=["Word", "Frequency"]).set_index("Word")
        st.bar_chart(df_freq, color="#4A90E2")
    else:
        st.warning("No valid words found to chart after applying filtering rules.")

with right_col:
    st.subheader("Spelling & Review")
    st.caption("Highlighted words indicate possible misspellings:")
    st.markdown(" ".join(highlighted_tokens))

    if misspelled_words:
        with st.expander("View Spelling Suggestions"):
            for bad_word in sorted(misspelled_words):
                suggestion = spell.correction(bad_word)
                st.write(f"**{bad_word}** → {suggestion if suggestion else 'No suggestion'}")
