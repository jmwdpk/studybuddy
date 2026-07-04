"""Pollinations API helpers (text via openai-fast, images via zimage) with BYOP support."""

from __future__ import annotations

import streamlit as st
import requests
from openai import OpenAI

TEXT_MODEL = "openai-fast"
IMAGE_MODEL = "zimage"

# Default public token; overridden when the user provides their own pollen token.
DEFAULT_TOKEN = "pollinations"
TEXT_BASE_URL = "https://text.pollinations.ai/openai"
IMAGE_BASE_URL = "https://image.pollinations.ai/prompt"


def _byop_state() -> tuple[str, str]:
    """Return (api_token, referrer) from session state (BYOP overrides)."""
    token = st.session_state.get("byop_token") or DEFAULT_TOKEN
    referrer = st.session_state.get("byop_referrer") or ""
    return token, referrer


@st.cache_resource
def _cached_client(api_token: str) -> OpenAI:
    return OpenAI(api_key=api_token, base_url=TEXT_BASE_URL)


def _get_client() -> OpenAI:
    token, _ = _byop_state()
    # cache per-token so switching pollen doesn't reuse a stale client
    return _cached_client(token)


def call_ai_text(system_prompt: str, user_content: str, max_tokens: int | None = None) -> str | None:
    """Call Pollinations text API via OpenAI-compatible endpoint (openai-fast)."""
    try:
        client = _get_client()
        kwargs = {
            "model": TEXT_MODEL,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content},
            ],
        }
        _, referrer = _byop_state()
        if referrer:
            kwargs["extra_headers"] = {"X-Referrer": referrer}
        if max_tokens:
            kwargs["max_tokens"] = max_tokens
        resp = client.chat.completions.create(**kwargs)
        return resp.choices[0].message.content
    except Exception as e:
        st.error(f"AI text error: {e}")
        return None


def build_image_url(prompt: str, width: int = 1024, height: int = 1024) -> str:
    """Build a Pollinations image URL for the zimage model with optional BYOP referrer."""
    _, referrer = _byop_state()
    enc = requests.utils.quote(prompt, safe="")
    params = {"model": IMAGE_MODEL, "width": width, "height": height, "nologo": "true"}
    if referrer:
        params["referrer"] = referrer
    req = requests.Request("GET", f"{IMAGE_BASE_URL}/{enc}", params=params).prepare()
    return req.url
