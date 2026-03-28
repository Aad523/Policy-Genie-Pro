# 📘 PolicyGenie Pro

### AI-Powered Insurance Policy Analyzer & Chatbot

---

## 🚀 Overview

**PolicyGenie Pro** is a smart web application built using **Streamlit** that helps users analyze insurance policy documents.
It can extract key information, generate summaries, detect risks, and even answer questions using a built-in chatbot.

---

## ✨ Features

### 📄 1. PDF Policy Upload

* Upload insurance policy documents (PDF format)
* Extracts full text using PyMuPDF (`fitz`)

### 📝 2. Smart Summarization

* Uses **TF-IDF based NLP** to generate concise summaries
* Adjustable summary length

### 🧠 3. Policy Type Detection

* Automatically detects:

  * Health Insurance
  * Vehicle Insurance
  * Life Insurance
  * Travel Insurance
  * Home Insurance

### 📌 4. Key Policy Points Extraction

* Highlights important clauses like:

  * Coverage
  * Exclusions
  * Claims
  * Benefits

### ⚠️ 5. Risk Alert Detection

* Detects critical terms such as:

  * Exclusion
  * Waiting period
  * Not covered
  * Deductibles

### 🤖 6. Document Chatbot (NO API Required)

* Ask questions about the uploaded policy
* Uses NLP similarity (TF-IDF + cosine similarity)
* Example:

  * "What is covered?"
  * "What are exclusions?"
  * "What is claim process?"

### ⬇️ 7. Download Summary

* Export generated summary as `.txt` file

---

## 🛠️ Tech Stack

| Category       | Tools Used                |
| -------------- | ------------------------- |
| Language       | Python                    |
| Framework      | Streamlit                 |
| NLP            | NLTK, Scikit-learn        |
| PDF Processing | PyMuPDF (fitz)            |
| ML Method      | TF-IDF

---



### Run the application

```bash
streamlit run app.py
```

---

## 📂 Project Structure

```bash
PolicyGenie-Pro/
│── app.py
│── README.md
│── requirements.txt
│── sample_policies/
```

---

## 💡 How It Works

1. Upload a PDF policy
2. Text is extracted using PyMuPDF
3. NLP preprocessing is applied
4. TF-IDF is used for:

   * Summarization
   * Chatbot responses
5. Key insights are displayed in UI tabs

---

## 🎯 Example Use Cases

* Insurance policy analysis
* Legal document summarization
* Risk detection in contracts
* Quick policy understanding for users

---

## 🔥 Future Enhancements

* ✅ AI-based summarization (OpenAI / Gemini)
* ✅ Coverage vs Exclusion classification
* ✅ PDF report generation
* ✅ Multi-document comparison
* ✅ Voice-based chatbot

---

## 👩‍💻 Author

**Aadneya Kadav**
B.Tech Computer Engineering (Data Analytics Enthusiast)

---
