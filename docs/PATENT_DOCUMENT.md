# Patent Disclosure Document (Draft)

**Title of Invention:** Integrity-Aware, Multi-Provider Generative AI Academic Study Assistant with Page-Indexed Document Grounding  
**Applicant / Inventor:** Olivia1600 (`bhuvanachar2@gmail.com`)  
**Project Name:** CampusMate  
**Date:** December 20, 2026  

> *Note: Prepared as an academic patent specification draft for the "Patent Document (wherever applicable)" project deliverable.*

---

## 1. Field of the Invention
The present invention relates generally to educational technology and Generative Artificial Intelligence (GenAI) software systems, and more particularly to a multi-provider Large Language Model (LLM) study assistant incorporating academic-integrity constraints, structured prompt workflows, and page-indexed document grounding.

## 2. Background of the Invention
Conventional LLM chat interfaces allow students to enter arbitrary prompts and receive unconstrained text completions. In higher-education environments, this creates several technical and pedagogical drawbacks:
- Students must manually engineer prompts for distinct study tasks (summarization, note formatting, outlining).
- Unconstrained generation can produce complete, submission-ready assignment solutions, undermining academic integrity.
- Queries over uploaded study materials frequently lack page-level attribution or hallucinate facts outside the source document.
- Dependency on a single LLM vendor creates availability bottlenecks when rate limits or server overloads (`HTTP 503` / `UNAVAILABLE`) occur.

## 3. Summary of the Invention
The invention (**CampusMate**) provides a unified web application that routes structured academic workflows through a provider-agnostic streaming abstraction with built-in responsible-use guardrails:
1. **Provider-Isolated Key & Stream Routing:** Dynamically selects between multiple LLM backends (e.g., OpenRouter SSE streaming and Google Gemini SDK streaming) using provider-specific credential resolution, linear-backoff retries, and Server-Sent Event (SSE) error-payload inspection.
2. **Integrity-Enforced Prompt Templates:** Includes an assignment-brainstorming module featuring a user-selectable *ideas-only* constraint (`Avoid writing a complete draft`) that restricts LLM output to angles, investigative questions, outlines, source types, and counterarguments.
3. **Page-Indexed PDF Grounding:** Rewinds seekable PDF streams, extracts text per page with `[Page N]` markers, caps context length, and instructs the LLM to answer exclusively from the extracted text while citing page numbers in brackets.
4. **Centralized Institutional Guardrails:** Prepends a persistent system instruction across all workflows prohibiting fabrication of official institutional records (attendance, marks, policies, deadlines).

## 4. Brief Description of System Components
- **User Interface Layer (`configure_page`, `main`):** Renders a sidebar for provider/model display and masked API key entry, a persistent responsible-use notice, and five dedicated tabs (`Chat`, `Assignment Ideas`, `Study Notes`, `Summarizer`, `PDF Q&A`).
- **Configuration Layer (`get_provider`, `get_env_api_key`, `get_api_key`):** Resolves credentials according to the active `AI_PROVIDER` with session-state fallback.
- **Document Extraction Layer (`extract_pdf_text`):** Uses `pypdf.PdfReader` to extract non-empty pages tagged with `[Page N]`.
- **Streaming & Retry Layer (`stream_response`, `stream_openrouter`, `stream_gemini`):** Streams token deltas in real time (`st.write_stream`), preserves multi-turn history (`_build_gemini_contents` / OpenRouter `messages`), and retries transient errors up to 3 attempts.

## 5. Claims (Draft)
1. **A computer-implemented academic study assistance system** comprising:
   - a user interface presenting specialized academic modules including conversational chat, assignment brainstorming, study-note generation, text summarization, and PDF question answering;
   - a provider-agnostic streaming module configured to route requests to at least two distinct Large Language Model providers based on configuration state, perform multi-attempt backoff retries on transient failures, and detect error payloads embedded within streaming responses; and
   - a document-grounding module that rewinds an uploaded PDF stream, extracts text per page with embedded `[Page N]` identifiers, and constrains generation to the extracted context with bracketed page citations.
2. **The system of claim 1**, wherein the assignment brainstorming module includes a selectable integrity constraint that modifies the generated prompt to prohibit producing a complete finished answer while outputting key angles, investigative questions, an outline, credible source types, and counterarguments.
3. **The system of claim 1**, wherein a centralized system instruction is prepended to all model requests to prevent the system from presenting itself as an official university source or inferring attendance, marks, policies, or deadlines.
