import os
import time
import json
from typing import Iterator

import streamlit as st
from dotenv import load_dotenv
from pypdf import PdfReader
import requests

try:
    from google import genai
    from google.genai import types
except ImportError:
    genai = None
    types = None


load_dotenv()

SYSTEM_INSTRUCTION = (
    "You are CampusMate, a helpful university study assistant. "
    "Explain clearly and accurately, adapt to the student's level, and use "
    "step-by-step reasoning only when it helps understanding. Do not present "
    "yourself as an official university source. Never state or infer attendance, "
    "marks, policies, or deadlines. For document questions, answer only from the "
    "provided context and say when the context is insufficient."
)


def configure_page() -> None:
    st.set_page_config(
        page_title="CampusMate",
        page_icon="CM",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    st.markdown(
        """
        <style>
        [data-testid="stSidebar"] { background: #f5f7fb; }
        .main-title { font-size: 2.2rem; font-weight: 800; margin-bottom: 0.2rem; }
        .subtle { color: #65758b; }
        .disclaimer {
            background: #fff7e6; border-left: 4px solid #f5a623;
            padding: 0.75rem 1rem; border-radius: 0.35rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def get_provider() -> str:
    return os.getenv("AI_PROVIDER", "openrouter").strip().lower() or "openrouter"


def get_env_api_key(provider: str | None = None) -> str:
    active_provider = (provider or get_provider()).strip().lower()
    env_var = "OPENROUTER_API_KEY" if active_provider == "openrouter" else "GOOGLE_API_KEY"
    return os.getenv(env_var, "").strip().strip("\"'")


def get_api_key(provider: str | None = None) -> str:
    configured_key = get_env_api_key(provider)
    if configured_key:
        return configured_key
    return st.session_state.get("api_key", "").strip().strip("\"'")


def extract_pdf_text(uploaded_file) -> str:
    if hasattr(uploaded_file, "seek"):
        uploaded_file.seek(0)
    reader = PdfReader(uploaded_file)
    pages = []
    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        if text.strip():
            pages.append(f"[Page {page_number}]\n{text.strip()}")
    return "\n\n".join(pages).strip()


def stream_response(
    prompt: str,
    api_key: str,
    messages: list[dict[str, str]] | None = None,
) -> Iterator[str]:
    provider = get_provider()
    if provider == "openrouter":
        yield from stream_openrouter(prompt, api_key, messages=messages)
        return
    yield from stream_gemini(prompt, api_key, messages=messages)


def _build_gemini_contents(prompt: str, messages: list[dict[str, str]] | None):
    if not messages:
        return prompt
    formatted = []
    for msg in messages:
        role = "model" if msg.get("role") == "assistant" else "user"
        content = msg.get("content", "")
        if content:
            formatted.append({"role": role, "parts": [{"text": content}]})
    return formatted or prompt


def stream_gemini(
    prompt: str,
    api_key: str,
    messages: list[dict[str, str]] | None = None,
) -> Iterator[str]:
    if genai is None or types is None:
        raise RuntimeError(
            "The Google GenAI package is not installed. Run: pip install -r requirements.txt"
        )
    if not api_key:
        raise RuntimeError("Enter a Google API key or set GOOGLE_API_KEY.")

    client = genai.Client(api_key=api_key)
    model = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
    contents = _build_gemini_contents(prompt, messages)
    max_attempts = 3

    for attempt in range(1, max_attempts + 1):
        try:
            response = client.models.generate_content_stream(
                model=model,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_INSTRUCTION,
                    temperature=0.5,
                ),
            )
            yielded = False
            for chunk in response:
                if chunk.text:
                    yielded = True
                    yield chunk.text
            if yielded:
                return
            raise RuntimeError("Gemini returned an empty response.")
        except Exception as exc:
            message = str(exc)
            if "503" in message or "high demand" in message.lower() or "UNAVAILABLE" in message:
                if attempt < max_attempts:
                    time.sleep(attempt * 2)
                    continue
                raise RuntimeError(
                    "Gemini is temporarily overloaded. Please wait a minute, then try again."
                ) from exc
            raise


def stream_openrouter(
    prompt: str,
    api_key: str,
    messages: list[dict[str, str]] | None = None,
) -> Iterator[str]:
    if not api_key:
        raise RuntimeError("Enter an OpenRouter API key or set OPENROUTER_API_KEY.")

    model = os.getenv("OPENROUTER_MODEL", "openrouter/free")
    max_attempts = 3
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "X-Title": os.getenv("OPENROUTER_APP_NAME", "CampusMate"),
    }
    site_url = os.getenv("OPENROUTER_SITE_URL", "").strip()
    if site_url:
        headers["HTTP-Referer"] = site_url

    chat_messages = [{"role": "system", "content": SYSTEM_INSTRUCTION}]
    if messages:
        chat_messages.extend(
            {"role": m["role"], "content": m["content"]}
            for m in messages
            if m.get("content")
        )
    else:
        chat_messages.append({"role": "user", "content": prompt})

    for attempt in range(1, max_attempts + 1):
        try:
            with requests.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers=headers,
                json={
                    "model": model,
                    "messages": chat_messages,
                    "stream": True,
                },
                stream=True,
                timeout=60,
            ) as response:
                if not response.ok:
                    detail = response.text.strip()
                    try:
                        detail = response.json().get("error", {}).get("message", detail)
                    except Exception:
                        pass
                    raise RuntimeError(
                        f"OpenRouter returned HTTP {response.status_code}: {detail}"
                    )

                yielded = False
                for raw_line in response.iter_lines(decode_unicode=True):
                    if not raw_line or not raw_line.startswith("data:"):
                        continue
                    data = raw_line[5:].strip()
                    if data == "[DONE]":
                        break
                    try:
                        payload = json.loads(data)
                    except json.JSONDecodeError:
                        continue
                    if "error" in payload:
                        err = payload["error"]
                        msg = err.get("message", str(err)) if isinstance(err, dict) else str(err)
                        raise RuntimeError(f"OpenRouter error: {msg}")
                    choices = payload.get("choices", [])
                    if not choices:
                        continue
                    text = choices[0].get("delta", {}).get("content")
                    if text:
                        yielded = True
                        yield text
                if yielded:
                    return
                raise RuntimeError("OpenRouter returned an empty response.")
        except requests.RequestException as exc:
            if attempt < max_attempts:
                time.sleep(attempt * 2)
                continue
            raise RuntimeError(
                "OpenRouter is temporarily unavailable. Check the connection and try again."
            ) from exc


def render_chat(api_key: str) -> None:
    st.subheader("General academic chat")
    for message in st.session_state.chat_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    prompt = st.chat_input("Ask a question or request study help...")
    if prompt:
        st.session_state.chat_messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        with st.chat_message("assistant"):
            try:
                response = st.write_stream(
                    stream_response(
                        prompt,
                        api_key,
                        messages=st.session_state.chat_messages,
                    )
                )
                st.session_state.chat_messages.append(
                    {"role": "assistant", "content": response}
                )
            except Exception as exc:
                st.error(str(exc))


def assignment_brainstorm(api_key: str) -> None:
    st.subheader("Assignment brainstorming")
    st.caption("Generate ideas and a structure, not a submission-ready answer.")
    topic = st.text_area("Assignment topic or question", height=130)
    subject = st.text_input("Subject", placeholder="e.g., Environmental Science")
    level = st.selectbox("Level", ["Undergraduate", "Postgraduate", "High school"])
    ideas_only = st.checkbox("Avoid writing a complete draft", value=True)
    if st.button("Generate brainstorming ideas", type="primary", use_container_width=True):
        if not topic.strip():
            st.warning("Enter an assignment topic first.")
        else:
            instruction = (
                "Brainstorm ideas for a student assignment. "
                "Provide: 1) key angles, 2) questions to investigate, "
                "3) a clear outline, 4) credible source types to consult, "
                "and 5) potential counterarguments or limitations."
            )
            if ideas_only:
                instruction += " Do not produce a complete finished answer."
            prompt = (
                f"{instruction}\n\nSubject: {subject or 'Not specified'}\n"
                f"Level: {level}\nAssignment: {topic}"
            )
            with st.spinner("Developing ideas..."):
                try:
                    st.write_stream(stream_response(prompt, api_key))
                except Exception as exc:
                    st.error(str(exc))


def study_notes(api_key: str) -> None:
    st.subheader("Study-note generator")
    content = st.text_area(
        "Paste lecture notes or a topic",
        height=220,
        placeholder="Paste text here...",
    )
    format_choice = st.radio(
        "Note format",
        ["Concise summary", "Detailed notes", "Flashcards", "Exam revision sheet"],
        horizontal=True,
    )
    if st.button("Create study notes", type="primary", use_container_width=True):
        if not content.strip():
            st.warning("Add notes or a topic to continue.")
        else:
            prompt = (
                f"Transform the following study material into {format_choice.lower()}. "
                "Use headings, bullets, key terms, examples, and a short review checklist. "
                "Preserve technical accuracy.\n\nSTUDY MATERIAL:\n"
                f"{content}"
            )
            with st.spinner("Creating notes..."):
                try:
                    st.write_stream(stream_response(prompt, api_key))
                except Exception as exc:
                    st.error(str(exc))


def summarize_text(api_key: str) -> None:
    st.subheader("Text summarizer")
    text = st.text_area("Text to summarize", height=240)
    length = st.select_slider(
        "Summary length",
        options=["Short", "Medium", "Detailed"],
        value="Medium",
    )
    if st.button("Summarize", type="primary", use_container_width=True):
        if not text.strip():
            st.warning("Enter text to summarize.")
        else:
            prompt = (
                f"Summarize the text below at a {length.lower()} level. "
                "Include the main thesis, key supporting points, and important terms. "
                "Keep the summary faithful to the source.\n\nTEXT:\n"
                f"{text}"
            )
            with st.spinner("Summarizing..."):
                try:
                    st.write_stream(stream_response(prompt, api_key))
                except Exception as exc:
                    st.error(str(exc))


def pdf_qa(api_key: str) -> None:
    st.subheader("Ask a PDF")
    uploaded_file = st.file_uploader("Upload a PDF", type=["pdf"])
    if uploaded_file:
        try:
            context = extract_pdf_text(uploaded_file)
        except Exception as exc:
            st.error(f"Could not read the PDF: {exc}")
            return

        if not context:
            st.warning("No readable text was found in this PDF.")
            return

        st.success(f"Read {len(context):,} characters of document text.")
        question = st.text_area("Question", height=110)
        if st.button("Ask about the document", type="primary", use_container_width=True):
            if not question.strip():
                st.warning("Enter a question.")
            else:
                prompt = (
                    "Answer the question using only the document context below. "
                    "Cite page numbers in brackets when available. If the answer is "
                    "not in the context, explicitly say that it is not provided.\n\n"
                    f"DOCUMENT CONTEXT:\n{context[:90000]}\n\nQUESTION:\n{question}"
                )
                with st.spinner("Searching the document context..."):
                    try:
                        st.write_stream(stream_response(prompt, api_key))
                    except Exception as exc:
                        st.error(str(exc))


def main() -> None:
    configure_page()
    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []

    st.markdown('<div class="main-title">CampusMate</div>', unsafe_allow_html=True)
    st.markdown(
        '<p class="subtle">AI-powered academic study assistance</p>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="disclaimer"><strong>Responsible-use notice:</strong> '
        "CampusMate is a prototype and is not an official university source. "
        "Do not rely on it for attendance, marks, policies, or deadlines.</div>",
        unsafe_allow_html=True,
    )

    with st.sidebar:
        st.header("Setup")
        provider = get_provider()
        env_key = get_env_api_key(provider)
        if env_key:
            api_key = env_key
            st.success("API key loaded from environment")
        else:
            api_key = st.text_input(
                "OpenRouter API key" if provider == "openrouter" else "Google Gemini API key",
                type="password",
                key="api_key",
                help="Create a key on OpenRouter or Google AI Studio.",
            )
            if not api_key:
                st.info("Add a key to enable GenAI features.")

        st.divider()
        st.caption("AI provider")
        st.code(
            "OpenRouter"
            if provider == "openrouter"
            else "Google Gemini"
        )
        st.caption("Model")
        st.code(
            os.getenv("OPENROUTER_MODEL", "openrouter/free")
            if provider == "openrouter"
            else os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
        )
        if st.button("Clear chat", use_container_width=True):
            st.session_state.chat_messages = []
            st.rerun()

    tool = st.tabs([
        "Chat",
        "Assignment Ideas",
        "Study Notes",
        "Summarizer",
        "PDF Q&A",
    ])

    with tool[0]:
        render_chat(api_key)
    with tool[1]:
        assignment_brainstorm(api_key)
    with tool[2]:
        study_notes(api_key)
    with tool[3]:
        summarize_text(api_key)
    with tool[4]:
        pdf_qa(api_key)


if __name__ == "__main__":
    main()
