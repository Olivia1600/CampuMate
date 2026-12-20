# CampusMate — YouTube Video Script & Demo Guide

Use this script to record your YouTube explanation and working demonstration video (recommended length: **5–7 minutes**).

---

## Checklist of Required Sections (from Submission Email)
- [ ] Problem statement and objectives
- [ ] Proposed methodology and architecture
- [ ] Technologies, tools and models used
- [ ] Implementation and working demonstration
- [ ] Results and outcomes
- [ ] Key contributions and future scope

---

## 1. Introduction, Problem Statement & Objectives (~1 min)
**Visual:** Show title slide or the `CampusMate` app home screen (`streamlit run app.py`).

**Narration:**
> "Hello everyone. Today I am presenting **CampusMate**, our Generative AI and LLM project—an AI-powered academic study assistant built with Python and Streamlit.
>
> **Problem Statement:** Students increasingly use general-purpose AI chatbots for studying, but raw chat interfaces have major drawbacks: students have to repeatedly craft prompts for notes or summaries, open-ended prompts can generate full assignments instead of helping them think, LLMs can hallucinate facts when reading course PDFs, and students might mistake AI answers for official university policies or deadlines.
>
> **Objectives:** Our goal with CampusMate was to build a lightweight, responsible-use study assistant that:
> 1. Organizes academic help into five structured workflows.
> 2. Supports multiple LLM providers—OpenRouter and Google Gemini—with reliable streaming.
> 3. Grounds PDF Q&A strictly in page-numbered document text.
> 4. Enforces academic integrity and clear responsible-use guardrails."

---

## 2. Proposed Methodology & Architecture (~1 min)
**Visual:** Show the architecture diagram in `docs/PROJECT_REPORT.md` or walk through `app.py`.

**Narration:**
> "Let's look at the system architecture. CampusMate has four main layers:
> 1. **Streamlit Web UI:** A sidebar for API key and provider configuration, a persistent responsible-use disclaimer banner, and five task tabs.
> 2. **Prompt Builders & Session State:** Each tab builds a structured prompt tailored to the academic task, while `st.session_state.chat_messages` preserves multi-turn conversation history.
> 3. **PDF Extractor:** Using `pypdf`, uploaded PDFs are rewound and parsed page-by-page with `[Page N]` markers, capped at 90,000 characters.
> 4. **Unified Streaming Layer:** `stream_response()` routes requests to either OpenRouter via Server-Sent Events or Google Gemini via the `google-genai` SDK, with up to 3 automatic retries on transient network or 503 errors."

---

## 3. Technologies, Tools & Models Used (~45 sec)
**Visual:** Show `requirements.txt` and `.env.example` in your editor.

**Narration:**
> "For technologies and models:
> - **Language & UI:** Python 3.11 and Streamlit (`streamlit>=1.40,<2`).
> - **LLM Providers & Models:** OpenRouter (defaulting to `openrouter/free` via `requests` SSE streaming) and Google Gemini (`google-genai`, defaulting to `gemini-3.8-flash`).
> - **PDF & Config:** `pypdf` for PDF text extraction and `python-dotenv` for environment configuration.
> - **Testing:** Python's built-in `unittest` and Streamlit's `AppTest` framework."

---

## 4. Implementation & Working Demonstration (~2 min)
**Visual:** Run the app in your terminal:
```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```
Switch to the browser and demonstrate each tab live:
1. **Sidebar & Disclaimer:** Point out the Responsible-use notice and API key / provider setup in the sidebar.
2. **Chat Tab:** Ask a study question (e.g., *"Explain Newton's second law with an example"*), then ask a follow-up (*"Give me one practice problem on it"*) to show multi-turn memory.
3. **Assignment Ideas Tab:** Enter a topic (e.g., *"Impact of Urban Heat Islands"*), keep **"Avoid writing a complete draft"** checked, and click **Generate brainstorming ideas** to show the structured outline and angles.
4. **Study Notes Tab:** Paste a short paragraph, select **Flashcards** or **Exam revision sheet**, and click **Create study notes**.
5. **Summarizer Tab:** Paste text, choose **Short** or **Medium**, and click **Summarize**.
6. **PDF Q&A Tab:** Upload a sample lecture PDF, show the extracted character count, ask a question, and highlight the `[Page N]` citation in the response.

---

## 5. Results & Outcomes (~45 sec)
**Visual:** Run the test suite in the terminal:
```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

**Narration:**
> "In terms of outcomes, CampusMate delivers real-time streaming responses across all five academic workflows with built-in responsible-use guardrails. All 4 automated unit tests in `tests/test_app.py` pass—covering PDF stream handling, provider-specific API key resolution, OpenRouter streaming with chat history, and SSE error detection—and the Streamlit `AppTest` smoke check runs with zero errors."

---

## 6. Key Contributions & Future Scope (~45 sec)
**Visual:** Show the GitHub repository `https://github.com/Olivia1600/CampuMate`.

**Narration:**
> "Our key contributions are:
> - Integrity-aware academic workflows instead of raw unguided chat.
> - A clean, provider-agnostic streaming layer supporting OpenRouter and Gemini.
> - Page-indexed PDF grounding with bracketed page citations.
>
> For **future scope**, we plan to add OCR support for scanned PDFs, vector-based Retrieval-Augmented Generation (RAG) for large textbooks beyond 90,000 characters, and one-click export of flashcards and study notes to Markdown or PDF.
>
> Thank you for watching! The full source code, documentation, and research paper are available in our GitHub repository linked below."
