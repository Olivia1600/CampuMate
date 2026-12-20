# CampusMate

CampusMate is a lightweight Streamlit prototype for university-focused academic
support using OpenRouter. It offers general chat, assignment brainstorming,
study-note generation, text summarization, and question answering over uploaded
PDF documents.

## Features

- Conversational academic assistance
- Assignment idea and outline brainstorming
- Multiple study-note formats
- Text summarization
- PDF text extraction and context-grounded question answering
- API key support through environment variables or the sidebar
- Responsible-use and data-limitations messaging

## Setup

1. Install Python 3.10 or later.
2. Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

3. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

4. Configure your OpenRouter API key. Copy `.env.example` to `.env`, then add
   your key:

   ```text
   AI_PROVIDER=openrouter
   OPENROUTER_API_KEY=your_openrouter_api_key_here
   OPENROUTER_MODEL=openrouter/free
   ```

   Alternatively, enter the key in the app sidebar.

5. Run the app:

   ```powershell
   .\.venv\Scripts\python.exe -m streamlit run app.py
   ```

## Testing

Run the included tests with:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Documentation & Deliverables

- [Project Report](docs/PROJECT_REPORT.md)
- [Research Paper](docs/RESEARCH_PAPER.md)
- [Patent Disclosure Document (Draft)](docs/PATENT_DOCUMENT.md)
- [YouTube Video Script & Demo Guide](docs/VIDEO_SCRIPT.md)

## Responsible use

CampusMate does not connect to official university records. It must not be used
as an authoritative source for attendance, marks, policies, or deadlines.
Always verify important academic information with official university sources.
Do not upload confidential or sensitive documents.
