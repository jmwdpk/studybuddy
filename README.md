# 📚 StudyBuddy — AI Learner Assistant

Turn your study notes into **infographics**, **simple explanations**, **cheat sheets**, and **spaced-repetition study timelines** — powered by the [Pollinations.AI](https://pollinations.ai) API.

## ✨ Features

| Feature | Model | Description |
|---------|-------|-------------|
| 🖼️ **Infographics** | `zimage` | Converts notes into a visual infographic poster. |
| 🧒 **Explain Like I'm 5** | `openai-fast` | Per-paragraph toggle that simplifies dense text into elementary terms. |
| 📋 **Cheat Sheet** | `openai-fast` | Compresses a whole document into a single-page markdown grid of core concepts & formulas. |
| 📅 **Study Timeline** | `openai-fast` | Generates a dated spaced-repetition schedule leading up to your exam. |

### Bring Your Own Pollen (BYOP)
Optionally supply your own Pollinations **pollen token** and **referrer** in the sidebar to use paid models or higher rate limits. Leave blank for the free default.

## 🚀 Quick Start

```bash
pip install -r requirements.txt
streamlit run app.py
```

Then open http://localhost:8501.

## 📁 Project Structure

```
studybuddy/
├── app.py                  # Streamlit entry point (UI + tabs)
├── requirements.txt
├── README.md
└── studybuddy/
    ├── __init__.py
    ├── api.py              # Pollinations text + image helpers (BYOP-aware)
    ├── parsers.py          # .txt/.md/.pdf/.docx text extraction
    └── features.py         # The 4 study features
```

## 📝 Supported Note Formats
`.txt`, `.md`, `.pdf`, `.docx` — or paste text directly into the Upload tab.

## 🛠️ Tech Stack
- **Frontend:** Streamlit
- **AI:** Pollinations.AI (OpenAI-compatible text endpoint + image endpoint)
- **Models:** `openai-fast` (text), `zimage` (images)

## 📄 License
MIT
