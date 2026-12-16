#Does not count digit numbers
#Does not count words that have no space or are too far in between(must be a logical word)
#Does count special symbols
#Try inputing different languages
#Ignore roman numbers
#Try to highlight mispelling
#Try to count paragraphs
#Do not count emojis and curse words
#fix paragraph counter and sentence counter when counting a singular word or a few words that dont count as a sentence or a paragraph


import streamlit as st
import pandas as pd
from spellchecker import SpellChecker
from docx import Document
from pypdf import PdfReader
import re
import emoji
from collections import Counter
import os
import sqlite3
from datetime import datetime

st.set_page_config(
    page_title="Q&R Text Analyzer",
    page_icon="📝",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Data Storage
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "text_history.db")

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

/* Overall page background and typography */
.stApp {
    background: linear-gradient(135deg, #f8f7ff 0%, #f2f6ff 55%, #fbf8ff 100%);
    color: #25213a;
}
.block-container {
    padding-top: 2.2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}
h1, h2, h3 {
    color: #35205f !important;
    letter-spacing: -0.4px;
}
h1 {
    font-weight: 800 !important;
}
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #f0eaff 0%, #f8f5ff 100%);
    border-right: 1px solid #e2d8fb;
}
[data-testid="stSidebar"] h2 {
    color: #4b2785 !important;
}

/* Input fields */
.stTextArea textarea, .stTextInput input,
[data-testid="stFileUploader"] section {
    border: 1px solid #d9cafa !important;
    border-radius: 12px !important;
    background: #ffffff !important;
}
.stTextArea textarea:focus {
    border: 2px solid #8A2BE2 !important;
    box-shadow: 0 0 0 3px rgba(138, 43, 226, 0.14) !important;
}
div[data-baseweb="select"] > div {
    border-radius: 10px;
    border-color: #d9cafa;
}

/* Buttons */
.stButton > button, .stFormSubmitButton > button {
    border: 0 !important;
    border-radius: 11px !important;
    background: linear-gradient(90deg, #7041c6, #9464df) !important;
    color: white !important;
    font-weight: 700 !important;
    transition: transform 0.15s ease, box-shadow 0.15s ease;
    box-shadow: 0 4px 12px rgba(91, 55, 160, 0.18);
}
.stButton > button:hover, .stFormSubmitButton > button:hover {
    transform: translateY(-1px);
    box-shadow: 0 7px 16px rgba(91, 55, 160, 0.25);
}

/* Metric cards */
[data-testid="stMetric"] {
    background: rgba(255, 255, 255, 0.88);
    border: 1px solid #e6ddf7;
    border-radius: 15px;
    padding: 16px 14px;
    box-shadow: 0 5px 18px rgba(63, 40, 105, 0.06);
}
[data-testid="stMetricLabel"] {
    color: #6c5a8e !important;
    font-weight: 650;
}
[data-testid="stMetricValue"] {
    color: #4b2785 !important;
    font-weight: 800;
}

/* Expanders, alerts, and charts */
[data-testid="stExpander"] {
    border: 1px solid #e3d9f5;
    border-radius: 12px;
    background: rgba(255,255,255,0.72);
}
[data-testid="stAlert"] {
    border-radius: 12px;
}
[data-testid="stPlotlyChart"], [data-testid="stVegaLiteChart"] {
    border-radius: 14px;
}
hr {
    border-color: #e5dcf4 !important;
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


# Data Storage
def create_history_table():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            input_text TEXT,
            language TEXT,
            file_name TEXT,
            date_time TEXT
        )
    """)

    conn.commit()
    conn.close()


def save_history(text, language, file_name):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO history (input_text, language, file_name, date_time)
        VALUES (?, ?, ?, ?)
    """, (
        text,
        language,
        file_name,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    conn.commit()
    conn.close()


def get_history():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, input_text, language, file_name, date_time
        FROM history
        ORDER BY id DESC
    """)

    records = cursor.fetchall()
    conn.close()

    return records


def delete_history(history_id):
    """Delete one saved analysis using its unique database ID."""
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM history WHERE id = ?", (history_id,))
    conn.commit()
    conn.close()


def delete_all_history():
    """Delete every saved analysis from the history table."""
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM history")
    conn.commit()
    conn.close()


def display_history():
    with st.sidebar.expander("📚 Previous Analysis History"):

        history_records = get_history()

        if history_records:
            # Separate control for clearing the entire history.
            if st.button(
                "🗑️ Delete All History",
                key="delete_all_history_button",
                use_container_width=True
            ):
                st.session_state["confirm_delete_all_history"] = True

            # Require confirmation before permanently clearing all records.
            if st.session_state.get("confirm_delete_all_history", False):
                st.warning("Are you sure you want to permanently delete all saved history?")
                confirm_col, cancel_col = st.columns(2)

                with confirm_col:
                    if st.button(
                        "Yes, Delete All",
                        key="confirm_delete_all_history_button",
                        type="primary",
                        use_container_width=True
                    ):
                        delete_all_history()
                        st.session_state["confirm_delete_all_history"] = False
                        st.success("All analysis history has been deleted.")
                        st.rerun()

                with cancel_col:
                    if st.button(
                        "Cancel",
                        key="cancel_delete_all_history_button",
                        use_container_width=True
                    ):
                        st.session_state["confirm_delete_all_history"] = False
                        st.rerun()

            st.markdown("---")

            for record in history_records:
                history_id, history_text, history_language, history_file, history_date = record

                date_col, delete_col = st.columns([5, 1], vertical_alignment="center")
                with date_col:
                    st.markdown(f"**{history_date}**")
                with delete_col:
                    if st.button(
                        "🗑️",
                        key=f"delete_history_{history_id}",
                        help="Delete this saved analysis"
                    ):
                        delete_history(history_id)
                        st.rerun()

                st.caption(f"File: {history_file}")
                st.caption(f"Language: {history_language}")

                st.text_area(
                    "Previous Input:",
                    value=history_text,
                    height=120,
                    disabled=True,
                    key=f"history_{history_id}"
                )

                st.markdown("---")

        else:
            st.info("No previous analysis history found.")
            st.session_state["confirm_delete_all_history"] = False


create_history_table()


#language Detection
@st.cache_resource
def get_language_spellcheckers():
    spellcheckers = {}

    for language in ["en", "es", "fr", "de", "pt", "it", "ru"]:
        try:
            spellcheckers[language] = SpellChecker(language=language)
        except (ValueError, OSError):
            pass

    return spellcheckers


def check_language(text, selected_language):
    words = re.findall(r"[^\W\d_]+", text.lower(), flags=re.UNICODE)

    if len(words) < 5:
        return None

    spellcheckers = get_language_spellcheckers()

    if selected_language not in spellcheckers:
        return None

    scores = {}

    for language, spell in spellcheckers.items():
        correct_words = sum(1 for word in words if word in spell)
        scores[language] = correct_words / len(words)

    if not scores:
        return None

    highest_score = max(scores.values())

    if highest_score < 0.35:
        return None

    best_languages = [
        language for language, score in scores.items()
        if score == highest_score
    ]

    return selected_language in best_languages


# Sidebar Settings
# Might add maximum word length THAT is selected to be included in the count word in settings

# Settings title with a celebration button immediately beside it
settings_title_col, balloon_col = st.sidebar.columns([5, 1], vertical_alignment="center")
settings_title_col.header("Text Settings ⚙️")
if balloon_col.button("🎈", help="Celebrate with balloons!"):
    st.balloons()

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

    display_history()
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


# Language Detection
is_correct_lang = check_language(
    final_text,
    lang_options[selected_lang]
)

if is_correct_lang is False:
    st.warning(
        "Language Mismatch! Your text does not appear to match "
        "the language selected in the settings."
    )
    st.stop()

elif is_correct_lang is None:
    st.warning(
        "Unable to determine the language. Please enter more text "
        "or check your selected language."
    )
    st.stop()


# Save analyzed text to history
if uploaded_file is not None:
    file_name = uploaded_file.name
else:
    file_name = "Typed Text"

save_history(
    final_text,
    selected_lang,
    file_name
)

# Show updated history
display_history()


# Counting and excluding
# Logic for checking spelling of words

spell = get_spellchecker(lang_options[selected_lang])

#remove emojis so they aren't counted as symbols or words
text_no_emoji = emoji.replace_emoji(
    final_text,
    replace=""
)

# Paragraph count
# A paragraph must contain at least 3 sentences.
# Blank lines separate paragraphs; consecutive lines without a blank line
# are treated as part of the same paragraph.
paragraphs = [
    p.strip()
    for p in re.split(r"\n\s*\n+", text_no_emoji.strip())
    if p.strip()
]

paragraph_count = 0

for paragraph in paragraphs:
    paragraph_sentences = [
        sentence.strip()
        for sentence in re.split(r"[.!?。！？]+", paragraph)
        if sentence.strip()
    ]

    if len(paragraph_sentences) >= 3:
        paragraph_count += 1
# A paragraph is a block of text separated from the next paragraph
# by one or more blank lines. Multiple sentences on the same line
# (or on consecutive lines without a blank line) count as ONE paragraph.
paragraphs = [
    p.strip()
    for p in re.split(r"\n\s*\n+", text_no_emoji.strip())
    if p.strip()
]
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
    elif is_curse:
        # Show excluded curse words in Spelling & Review with strikethrough.
        # Keep any punctuation attached to the original word.
        word_start = token.find(cleaned)
        if word_start != -1:
            word_end = word_start + len(cleaned)
            crossed_out_token = (
                token[:word_start]
                + f"~~{cleaned}~~"
                + token[word_end:]
            )
            highlighted_tokens.append(crossed_out_token)
        else:
            highlighted_tokens.append(f"~~{token}~~")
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
