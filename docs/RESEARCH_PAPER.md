# CampusMate: A Responsible-Use, Multi-Provider Generative AI Study Assistant for Higher Education

**Author:** Bhuvan H G (`bhuvanachar2@gmail.com`)  
**Repository:** https://github.com/Olivia1600/CampuMate  
**Date:** December 20, 2026  

---

## Abstract

Large Language Models (LLMs) are increasingly adopted by university students for concept explanation, note preparation, and document comprehension. However, general-purpose chat interfaces often encourage over-reliance, generate ungrounded answers on course materials, and lack safeguards against academic dishonesty or misinformation regarding institutional policies. This paper presents **CampusMate**, a lightweight, open-source Streamlit application that structures LLM interactions into five focused academic workflows: multi-turn academic chat, integrity-aware assignment brainstorming, multi-format study-note generation, adjustable-length text summarization, and page-cited PDF question answering. CampusMate implements a unified streaming abstraction supporting both OpenRouter (`requests` SSE) and Google Gemini (`google-genai`), incorporating linear-backoff retries, SSE error detection, and strict system-level guardrails. Automated unit tests (`unittest`) and headless UI smoke tests (`AppTest`) validate key resolution, PDF stream handling, multi-turn history forwarding, and error surfacing.

**Keywords:** Generative AI, Large Language Models, Academic Study Assistant, Prompt Engineering, PDF Question Answering, Responsible AI, Streamlit.

---

## 1. Introduction

The rapid proliferation of Generative AI has transformed how students interact with academic content. While conversational AI tools can accelerate comprehension, using raw chat interfaces for university coursework presents three recurring limitations:

1. **Prompting Overhead:** Students spend unnecessary effort engineering prompts for routine tasks such as converting lecture transcripts into flashcards or summarizing dense readings.
2. **Academic Integrity & Over-Reliance:** Unconstrained prompts often yield complete, submission-ready essays instead of supporting critical thinking and outlining.
3. **Lack of Grounding and Institutional Boundaries:** Without explicit constraints, LLMs may hallucinate facts when answering questions about uploaded readings or fabricate university-specific deadlines, grading rules, and attendance policies.

To address these challenges, we designed **CampusMate**—a modular web prototype that pairs task-specific prompt templates with explicit responsible-use guardrails and page-indexed PDF extraction.

---

## 2. System Design and Methodology

### 2.1 Dual-Provider Streaming Architecture
CampusMate decouples the user interface from specific LLM vendors through a unified generator interface `stream_response(prompt, api_key, messages)`. Based on the `AI_PROVIDER` environment variable, requests route to either:

- **OpenRouter (`stream_openrouter`):** Sends streaming `POST` requests to `https://openrouter.ai/api/v1/chat/completions` using `requests` (`stream=True`, `timeout=60`), parsing Server-Sent Events (`data:` lines) and yielding `delta.content` tokens incrementally.
- **Google Gemini (`stream_gemini`):** Uses the `google-genai` SDK (`client.models.generate_content_stream`) with `temperature=0.5` and `system_instruction` configured via `types.GenerateContentConfig`.

To improve reliability under transient network or API load issues, both providers implement a 3-attempt retry loop with `attempt * 2` second backoff for `requests.RequestException` (OpenRouter) and `503` / `UNAVAILABLE` / high-demand responses (Gemini). Furthermore, `stream_openrouter` inspects parsed JSON chunks for embedded `error` objects—preventing silent failures when an upstream provider returns an error inside an HTTP `200 OK` SSE stream.

### 2.2 Multi-Turn Context Management
In the **Chat** module (`render_chat`), conversation history is stored in `st.session_state.chat_messages`. Both providers receive the full conversation history: OpenRouter receives system + user/assistant message dictionaries directly, while Gemini maps `"assistant"` roles to `"model"` via `_build_gemini_contents`.

### 2.3 Page-Indexed PDF Grounding
For document-grounded question answering (`pdf_qa`), `extract_pdf_text` rewinds seekable file streams (`seek(0)`) and extracts text page-by-page using `pypdf.PdfReader`. Non-empty pages are prefixed with `[Page N]` markers. When a student submits a question, the extracted text (bounded to `context[:90000]` characters) is embedded in a prompt instructing the model to answer *only* from the provided context, cite page numbers in brackets, and explicitly state when the context is insufficient.

### 2.4 Task-Specific Academic Workflows
- **Assignment Brainstorming (`assignment_brainstorm`):** Accepts topic, subject, and academic level (`Undergraduate`, `Postgraduate`, `High school`). When the *Avoid writing a complete draft* option is enabled (default `True`), the prompt explicitly restricts output to key angles, investigative questions, an outline, credible source types, and counterarguments.
- **Study-Note Generator (`study_notes`):** Formats raw notes into one of four selectable structures: *Concise summary*, *Detailed notes*, *Flashcards*, or *Exam revision sheet*.
- **Text Summarizer (`summarize_text`):** Controls summary granularity across *Short*, *Medium*, and *Detailed* levels.

### 2.5 Responsible-Use Guardrails
All prompts share a centralized `SYSTEM_INSTRUCTION` that forbids the model from presenting itself as an official university source or stating/inferring attendance, marks, policies, or deadlines. A persistent disclaimer banner reinforces these boundaries in the UI.

---

## 3. Implementation Details

The prototype is implemented in Python 3.11 using:
- `streamlit>=1.40,<2` for reactive UI rendering and token streaming (`st.write_stream`),
- `google-genai>=1.0` for Gemini API access,
- `requests>=2.31` for OpenRouter SSE streaming,
- `pypdf>=5.0` for PDF text extraction, and
- `python-dotenv>=1.0` for `.env` configuration.

Provider-specific API key resolution (`get_env_api_key`) ensures `OPENROUTER_API_KEY` is used when `AI_PROVIDER=openrouter` and `GOOGLE_API_KEY` is used when `AI_PROVIDER=gemini`, with a password-masked sidebar input fallback.

---

## 4. Verification and Testing

Software correctness was verified through automated unit and integration checks:
1. **Static Compilation:** `python -m py_compile app.py tests/test_app.py` completed with zero syntax errors.
2. **Unit Test Suite (`tests/test_app.py`):** All 4 `unittest` cases passed:
   - Blank PDF extraction and stream-rewind verification (`PdfTextTest`).
   - Provider-isolated environment key resolution (`ApiKeyResolutionTest`).
   - Mocked OpenRouter SSE token streaming, multi-turn history forwarding, and SSE `error` payload exception handling (`OpenRouterStreamTest`).
3. **UI Smoke Test:** `streamlit.testing.v1.AppTest.from_file('app.py').run()` executed with 0 exceptions and 0 UI errors.

---

## 5. Limitations and Future Work

- **Scanned PDFs:** `pypdf` extracts embedded text only; scanned image PDFs without an OCR layer return empty text and trigger a warning. Adding OCR preprocessing is a natural next step.
- **Context Window Truncation:** Documents exceeding 90,000 characters are truncated at `context[:90000]`. Implementing chunked Retrieval-Augmented Generation (RAG) with vector embeddings would enable querying full-length textbooks.
- **Empirical User Evaluation:** Current verification covers functional and unit-level correctness; future work includes controlled classroom usability studies to measure learning outcomes.

---

## 6. Conclusion

CampusMate demonstrates that a concise, well-structured Streamlit application can deliver practical, integrity-aware Generative AI assistance for students. By combining multi-provider streaming, page-cited PDF grounding, and explicit institutional disclaimers, the system provides a reliable foundation for responsible academic AI tooling.
