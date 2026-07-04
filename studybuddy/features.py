"""High-level study features built on top of the Pollinations API helpers."""

from __future__ import annotations

from datetime import datetime

from .api import call_ai_text, build_image_url

# ---------- 1. Infographics (zimage) ----------

def generate_infographic(notes: str, topic: str = "") -> str:
    """Return a Pollinations image URL for an infographic summarising the notes."""
    topic_hint = f" about {topic}" if topic else ""
    prompt = (
        "A clean, modern, educational infographic poster"
        f"{topic_hint}. Use icons, clear headings, and concise bullet points. "
        "Content to visualise:\n\n"
        f"{notes[:1500]}"
    )
    return build_image_url(prompt, width=1024, height=1280)


# ---------- 2. Explain Like I'm 5 (openai-fast) ----------

def explain_like_im_five(paragraph: str) -> str | None:
    """Simplify a dense paragraph into elementary terms."""
    return call_ai_text(
        system_prompt=(
            "You are a friendly teacher. Rewrite the user's text so a 5-year-old "
            "could understand it. Use simple words, short sentences, and a warm tone. "
            "Keep it accurate but very simple."
        ),
        user_content=paragraph,
    )


# ---------- 3. Cheat Sheet Creator (openai-fast) ----------

def create_cheatsheet(notes: str) -> str | None:
    """Compress a document into a single-page markdown grid of core concepts."""
    return call_ai_text(
        system_prompt=(
            "You are an expert study coach. Create a single-page cheat sheet from the "
            "provided notes. Output ONLY a compact markdown table grouped by theme, "
            "with columns: Concept | Definition | Key Formula / Example. "
            "Keep each cell short. Prioritise core formulas and definitions."
        ),
        user_content=notes,
    )


# ---------- 4. Pre-made Study Timelines (openai-fast) ----------

def build_study_timeline(notes: str, exam_date: str, today: str | None = None) -> str | None:
    """Generate a spaced-repetition schedule leading up to exam_date."""
    today = today or datetime.today().strftime("%Y-%m-%d")
    return call_ai_text(
        system_prompt=(
            "You are a study planner using spaced repetition (review intervals of "
            "1, 3, 7, 14, and 28 days before the exam, plus a final day-before review). "
            "Read the notes, identify the key topics, and produce a dated study schedule "
            "as a markdown table with columns: Date | Topic | Activity | Focus. "
            f"Today is {today} and the exam is on {exam_date}. "
            "Spread topics across the available days and ramp up review near the exam."
        ),
        user_content=notes,
    )
