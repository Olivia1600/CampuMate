# CampusMate: Project Report

**Project Title:** CampusMate — AI-Powered Academic Study Assistance Platform  
**Repository:** https://github.com/Olivia1600/CampuMate  
**Author:** Olivia1600 (`bhuvanachar2@gmail.com`)  
**Date:** December 20, 2026  

---

## 1. Executive Summary

**CampusMate** is a lightweight, responsible-use Generative AI web application built with Python and Streamlit to support university and high-school students with everyday academic workflows. Unlike generic chat interfaces, CampusMate organizes Large Language Model (LLM) capabilities into five purpose-built study tools: **General Academic Chat**, **Assignment Idea Brainstorming**, **Study-Note Generation**, **Text Summarization**, and **Context-Grounded PDF Question Answering**.

The system supports dual LLM backends—**OpenRouter** (default, using `openrouter/free` via Server-Sent Events streaming) and **Google Gemini** (`google-genai`, defaulting to `gemini-3.8-flash`)—configured through environment variables or an in-app sidebar input. Built-in system instructions and UI notices enforce academic integrity and prevent the assistant from fabricating official university records such as attendance, marks, policies, or deadlines.

---

## 2. Problem Statement and Objectives

### 2.1 Problem Statement
Students frequently rely on general-purpose LLM chatbots for studying, which introduces several challenges:
1. **Unstructured workflows:** Students must repeatedly craft prompts for summarizing readings, creating flashcards, or outlining assignments.
2. **Academic integrity risks:** Open-ended prompts often generate complete assignment essays rather than guiding ideation and critical thinking.
3. **Hallucinations on course materials:** Without explicit document grounding, LLMs may fabricate facts not present in lecture slides or textbooks.
4. **Misplaced authority:** Students may mistakenly treat AI outputs as authoritative university policy, grade, or deadline information.

### 2.2 Objectives
1. Provide a unified, low-friction Streamlit interface with dedicated academic study tools.
2. Support multi-provider LLM streaming (OpenRouter and Google Gemini) with automatic retry handling for transient failures.
3. Ground PDF question answering strictly in extracted, page-numbered document text (`[Page N]`).
4. Encourage ethical AI use via an "ideas-only" assignment brainstorming mode and explicit responsible-use guardrails.
5. Maintain clean, testable Python code with automated unit tests and smoke checks.

---

## 3. System Architecture and Methodology

### 3.1 High-Level Architecture

```text
+-------------------------------------------------------------------+
|                        Streamlit Web UI                           |
|  Sidebar (Provider/Model/API Key) + 5 Study Tabs + Disclaimer     |
+-------------------------------------------------------------------+
          |                    |                      |
          v                    v                      v
+-------------------+  +---------------+   +------------------------+
| Prompt Builders   |  | Session State |   | PDF Extractor (pypdf)  |
| - Brainstorming   |  | chat_messages |   | - Rewinds stream       |
| - Study Notes     |  | api_key       |   | - [Page N] markers     |
| - Summarizer      |  +---------------+   | - 90k char context cap |
| - PDF Q&A         |                      +------------------------+
+-------------------+                                 |
          |                                           |
          +---------------------+---------------------+
                                |
                                v
+-------------------------------------------------------------------+
|                  Unified Streaming Layer                          |
|         stream_response(prompt, api_key, messages)                |
+-------------------------------------------------------------------+
               |                                    |
               v                                    v
+-------------------------------+    +------------------------------+
| OpenRouter Provider           |    | Google Gemini Provider       |
| - requests.post (SSE stream)  |    | - google-genai SDK           |
| - 3x retry on RequestException|    | - 3x retry on 503/UNAVAILABLE|
| - SSE error payload detection |    | - temperature=0.5            |
+-------------------------------+    +------------------------------+
```

### 3.2 Core Components (`app.py`)
1. **Configuration & Key Resolution (`get_provider`, `get_env_api_key`, `get_api_key`):**
   - Reads `AI_PROVIDER` from `.env` or environment variables (defaults to `openrouter`).
   - Resolves `OPENROUTER_API_KEY` for OpenRouter or `GOOGLE_API_KEY` for Gemini, falling back to `st.session_state["api_key"]` entered in the sidebar password field.
2. **Unified Streaming Engine (`stream_response`, `stream_openrouter`, `stream_gemini`):**
   - Streams token chunks in real time using `st.write_stream(...)`.
   - Implements up to 3 retry attempts with linear backoff (`attempt * 2` seconds) for transient OpenRouter `requests.RequestException` errors and Gemini `503` / `UNAVAILABLE` / high-demand errors.
   - Parses OpenRouter SSE `data:` frames, handles `[DONE]`, and raises `RuntimeError` if an SSE `error` payload is returned inside an HTTP 200 stream.
3. **PDF Text Extraction (`extract_pdf_text`):**
   - Rewinds seekable file streams (`seek(0)`), iterates over `PdfReader(uploaded_file).pages`, and formats non-empty pages with `[Page {page_number}]` headers.
4. **Five Interactive Study Modules:**
   - **Chat (`render_chat`):** Multi-turn chat storing conversation history in `st.session_state.chat_messages` and forwarding full history to both OpenRouter and Gemini (`_build_gemini_contents`).
   - **Assignment Ideas (`assignment_brainstorm`):** Captures topic, subject, academic level (`Undergraduate`, `Postgraduate`, `High school`), and an `Avoid writing a complete draft` checkbox to generate angles, research questions, outlines, source types, and counterarguments.
   - **Study Notes (`study_notes`):** Converts pasted material into `Concise summary`, `Detailed notes`, `Flashcards`, or `Exam revision sheet`.
   - **Summarizer (`summarize_text`):** Produces `Short`, `Medium`, or `Detailed` summaries faithful to the source text.
   - **PDF Q&A (`pdf_qa`):** Extracts text from uploaded PDFs, truncates context to 90,000 characters (`context[:90000]`), and instructs the LLM to answer only from the context and cite page numbers in brackets.

---

## 4. Technologies, Tools, and Models Used

| Category | Technology / Tool | Version / Configuration | Purpose |
| :--- | :--- | :--- | :--- |
| **Language** | Python | 3.11.9 (3.10+ supported) | Core application runtime |
| **Web Framework** | Streamlit | `>=1.40,<2` (verified on `1.67.0`) | Interactive UI, tabs, sidebar, streaming output |
| **Primary LLM Gateway** | OpenRouter API | `openrouter/free` (configurable) | Multi-model chat completions via SSE |
| **Secondary LLM SDK** | Google GenAI SDK (`google-genai`) | `>=1.0`, `gemini-3.8-flash` | Native Gemini streaming with system instructions |
| **HTTP Client** | `requests` | `>=2.31` | Streaming POST requests to OpenRouter |
| **PDF Parsing** | `pypdf` | `>=5.0` | Page-by-page text extraction from uploaded PDFs |
| **Env Management** | `python-dotenv` | `>=1.0` | Loading `.env` configuration |
| **Testing** | `unittest`, `streamlit.testing.v1.AppTest` | Built-in | Unit tests and UI smoke testing |

---

## 5. Implementation and Verification Results

### 5.1 Responsible-Use Guardrails
Every LLM request includes `SYSTEM_INSTRUCTION`, which enforces:
- Clear, level-appropriate explanations.
- No impersonation of official university sources.
- No stating or inferring attendance, marks, policies, or deadlines.
- Strict context-only answering for document questions.

Additionally, `main()` renders a persistent **Responsible-use notice** banner at the top of the interface.

### 5.2 Automated Testing & Verification
The project was verified using the `.venv` Python environment:
1. **Syntax & Bytecode Check (`py_compile`):** `app.py` and `tests/test_app.py` compiled with 0 errors.
2. **Unit Tests (`python -m unittest discover -s tests -v`):** 4/4 tests passed:
   - `test_extract_pdf_text_includes_page_numbers`: Verifies blank PDF handling and stream rewinding.
   - `test_uses_provider_specific_env_key`: Verifies `get_env_api_key()` selects `GOOGLE_API_KEY` for Gemini and `OPENROUTER_API_KEY` for OpenRouter.
   - `test_streams_chunks_and_passes_history`: Verifies OpenRouter SSE chunk streaming and multi-turn message history forwarding (with mocked `requests.post`).
   - `test_surfaces_sse_error_payload`: Verifies SSE `error` payloads raise `RuntimeError` with the error message.
3. **Streamlit App Smoke Test (`AppTest.from_file('app.py').run()`):** Passed with 0 exceptions and 0 UI errors.

---

## 6. Key Contributions and Future Scope

### 6.1 Key Contributions
- **Pedagogically aligned AI workflows:** Separates brainstorming, note-taking, summarization, and document Q&A into structured templates with academic-integrity controls.
- **Provider-agnostic streaming:** Supports both OpenRouter and Google Gemini behind a single `stream_response` interface with retry logic and SSE error handling.
- **Transparent PDF grounding:** Preserves `[Page N]` markers during extraction so answers can cite exact pages.

### 6.2 Future Scope
- **OCR Support:** Integrate OCR (e.g., Tesseract or vision models) for scanned, image-based PDFs where `pypdf` extracts no text.
- **Vector Retrieval (RAG):** Add chunking and embedding-based retrieval for large textbooks exceeding the 90,000-character context window.
- **Export Options:** Allow exporting generated study notes, flashcards, and outlines to Markdown, PDF, or Anki-compatible formats.
- **Persistent Study Sessions:** Optional local storage or database integration to save past study sessions and uploaded document summaries.
