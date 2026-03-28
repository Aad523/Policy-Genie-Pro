import streamlit as st
import fitz
import nltk
import re
import numpy as np
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.corpus import stopwords
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ---------------- PAGE CONFIG ----------------
st.set_page_config(page_title="PolicyGenie Pro", layout="wide")

# ---------------- NLTK DOWNLOADS ----------------
nltk.download("punkt")
nltk.download("stopwords")

# ---------------- TITLE ----------------
st.title("📘 PolicyGenie Pro")
st.caption("Smart Policy Analyzer, Summarizer & Chatbot for Insurance Documents")

# ---------------- SIDEBAR ----------------
st.sidebar.header("⚙ Settings")

selected_policy_type = st.sidebar.selectbox(
    "Select Expected Policy Type",
    [
        "Auto Detect",
        "Health Insurance",
        "Vehicle Insurance",
        "Life Insurance",
        "Travel Insurance",
        "Home Insurance",
        "Other"
    ]
)

summary_length = st.sidebar.slider("Extractive Summary Length", 3, 12, 5)

# ---------------- FUNCTIONS ----------------
def extract_text_from_pdf(uploaded_file):
    text = ""
    pdf_bytes = uploaded_file.read()
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    for page in doc:
        text += page.get_text()
    return text


def clean_text(text):
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"[^a-zA-Z0-9.,:/()%\- ]", "", text)
    return text.strip()


def detect_policy_type(text):
    text = text.lower()

    categories = {
        "Health Insurance": [
            "hospital", "medical", "treatment", "health", "patient",
            "doctor", "surgery", "pre-existing", "diagnosis", "clinic"
        ],
        "Vehicle Insurance": [
            "vehicle", "car", "motor", "driver", "accident",
            "damage", "repair", "third party", "garage", "engine"
        ],
        "Life Insurance": [
            "life", "death", "nominee", "beneficiary",
            "insured person", "maturity", "policyholder"
        ],
        "Travel Insurance": [
            "travel", "trip", "baggage", "flight", "passport",
            "journey", "delay", "overseas", "cancellation"
        ],
        "Home Insurance": [
            "home", "house", "property", "fire", "theft",
            "building", "contents", "residence"
        ]
    }

    scores = {}
    for policy_name, keywords in categories.items():
        scores[policy_name] = sum(1 for word in keywords if word in text)

    best_match = max(scores, key=scores.get)
    if scores[best_match] == 0:
        return "Unknown"
    return best_match


def summarize_text_extractive(text, num_sentences=5):
    sentences = sent_tokenize(text)

    if len(sentences) == 0:
        return "No text found for summarization."

    stop_words = set(stopwords.words("english"))
    cleaned_sentences = []

    for sent in sentences:
        words = word_tokenize(sent.lower())
        words = [w for w in words if w.isalnum() and w not in stop_words]
        cleaned_sentences.append(" ".join(words))

    if not any(cleaned_sentences):
        return "Not enough meaningful content to summarize."

    vectorizer = TfidfVectorizer()
    X = vectorizer.fit_transform(cleaned_sentences).toarray()
    sentence_scores = np.sum(X, axis=1)

    num_sentences = min(num_sentences, len(sentences))
    top_indices = np.argsort(sentence_scores)[-num_sentences:]
    top_indices = sorted(top_indices)

    summary = " ".join([sentences[i] for i in top_indices])
    return summary


def extract_key_points(text, max_points=8):
    sentences = sent_tokenize(text)
    important_keywords = [
        "coverage", "covered", "exclusion", "excluded", "waiting period",
        "claim", "sum insured", "premium", "benefit", "liability",
        "not covered", "condition", "eligibility", "deductible"
    ]

    selected = []
    for sent in sentences:
        lower_sent = sent.lower()
        if any(keyword in lower_sent for keyword in important_keywords):
            selected.append(sent)

    return selected[:max_points]


def detect_risk_alerts(text):
    risk_words = [
        "exclusion",
        "waiting period",
        "not covered",
        "limitation",
        "deductible",
        "co-payment",
        "pre-existing disease",
        "claim rejected",
        "cancellation"
    ]

    lower_text = text.lower()
    alerts = [word for word in risk_words if word in lower_text]
    return alerts


def chatbot_answer(question, document_text, top_n=3):
    sentences = sent_tokenize(document_text)

    if not sentences:
        return "No content found in the document."

    corpus = sentences + [question]
    vectorizer = TfidfVectorizer(stop_words="english")
    tfidf_matrix = vectorizer.fit_transform(corpus)

    question_vector = tfidf_matrix[-1]
    sentence_vectors = tfidf_matrix[:-1]

    similarities = cosine_similarity(question_vector, sentence_vectors).flatten()
    top_indices = similarities.argsort()[-top_n:][::-1]

    best_score = similarities[top_indices[0]]

    if best_score < 0.1:
        return "I could not find a clear answer in the uploaded policy document."

    answer_sentences = [sentences[i] for i in top_indices if similarities[i] > 0]
    return " ".join(answer_sentences)


# ---------------- SESSION STATE ----------------
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "document_text" not in st.session_state:
    st.session_state.document_text = ""

# ---------------- FILE UPLOAD ----------------
uploaded_file = st.file_uploader("📂 Upload Policy PDF", type=["pdf"])

if uploaded_file:
    with st.spinner("Analyzing policy document..."):
        raw_text = extract_text_from_pdf(uploaded_file)

        if not raw_text.strip():
            st.error("No readable text found in the PDF.")
            st.stop()

        cleaned_text = clean_text(raw_text)
        detected_type = detect_policy_type(cleaned_text)
        st.session_state.document_text = raw_text

        if selected_policy_type != "Auto Detect":
            if detected_type != "Unknown" and selected_policy_type != detected_type:
                st.error(
                    f"❌ Uploaded document appears to be '{detected_type}', "
                    f"but you selected '{selected_policy_type}'."
                )
                st.stop()

        extractive_summary = summarize_text_extractive(cleaned_text, summary_length)
        key_points = extract_key_points(raw_text)
        alerts = detect_risk_alerts(raw_text)

    st.success("✅ Policy analyzed successfully")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Detected Policy Type", detected_type)
    with col2:
        st.metric("Total Words", len(raw_text.split()))
    with col3:
        st.metric("Total Sentences", len(sent_tokenize(raw_text)))

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📝 Summary",
        "📌 Key Points",
        "⚠ Risk Alerts",
        "🤖 Chatbot",
        "📄 Full Text"
    ])

    with tab1:
        st.subheader("Extractive Summary")
        st.text_area("Generated Summary", extractive_summary, height=250)

        st.download_button(
            label="⬇ Download Extractive Summary",
            data=extractive_summary,
            file_name="policy_summary.txt",
            mime="text/plain"
        )

    with tab2:
        st.subheader("Important Policy Clauses")
        if key_points:
            for idx, point in enumerate(key_points, start=1):
                st.write(f"{idx}. {point}")
        else:
            st.info("No major key clauses detected automatically.")

    with tab3:
        st.subheader("Risk Alerts")
        if alerts:
            st.warning("Important terms detected: " + ", ".join(alerts))
        else:
            st.success("No major risk keywords detected.")

    with tab4:
        st.subheader("🤖 Ask Questions About the Policy")


        user_question = st.text_input("Enter your question")

        if st.button("Ask"):
            if user_question.strip():
                answer = chatbot_answer(user_question, st.session_state.document_text)

                st.session_state.chat_history.append({
                    "question": user_question,
                    "answer": answer
                })

        if st.session_state.chat_history:
            st.subheader("Chat History")
            for chat in reversed(st.session_state.chat_history):
                st.markdown(f"**You:** {chat['question']}")
                st.markdown(f"**Bot:** {chat['answer']}")
                st.markdown("---")

    with tab5:
        st.subheader("Extracted Policy Text")
        st.text_area("Full Document Text", raw_text, height=500)

else:
    st.info("Upload a PDF policy document to begin analysis.")