# 📋 Meeting Notes Summarizer

A Streamlit web app that turns raw, messy meeting notes into a clean, structured internal document — in seconds.

## What it produces

From chaotic bullet points, it outputs:

- **Overview** — what the meeting was about
- **Key Decisions** — confirmed decisions only
- **Action Items** — who does what by when
- **Open Questions** — unresolved topics

Supports **English** and **Turkish** output.

## Tech stack

- **Python 3.11+**
- **Streamlit** — web UI
- **OpenAI API** — GPT-4o-mini

## Setup

```bash
git clone https://github.com/Erenvclk/meeting-notes-summarizer
cd meeting-notes-summarizer
pip install -r requirements.txt
python -m streamlit run app.py
```

> **Note:** If `streamlit run app.py` doesn't work, use `python -m streamlit run app.py` instead. This is common on Windows.

Enter your [OpenAI API key](https://platform.openai.com/api-keys) in the app — never stored.

## Use cases

- Project managers after sprint reviews
- Executives after board meetings
- Consultants after client calls
- Remote teams who need async meeting records

---
Built by Vahit Eren ÇElİK · [Upwork Profile](https://www.upwork.com/freelancers/~0105366d87793056d2)
