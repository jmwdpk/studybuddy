import streamlit as st

from studybuddy.api import DEFAULT_TOKEN
from studybuddy.parsers import extract_text
from studybuddy.features import (
    generate_infographic,
    explain_like_im_five,
    create_cheatsheet,
    build_study_timeline,
)

# ============== PAGE CONFIG ==============
st.set_page_config(
    page_title="StudyBuddy — AI Learner Assistant",
    page_icon="📚",
    layout="wide",
)

# ============== SESSION STATE ==============
defaults = {
    "notes_text": "",
    "byop_token": "",
    "byop_referrer": "",
    "eli5_results": {},        # paragraph index -> simplified text
    "cheatsheet_result": "",   # last generated cheat sheet
    "timeline_result": "",     # last generated timeline
    "infographic_url": "",     # last generated infographic URL
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ============== HELPERS ==============
def note_source_label():
    if st.session_state.notes_text:
        words = len(st.session_state.notes_text.split())
        return f"📝 {words} words loaded"
    return "⚠️ No notes loaded yet"

def ensure_notes():
    if not st.session_state.notes_text.strip():
        st.warning("Please upload notes or paste text first.")
        return False
    return True

# ============== SIDEBAR ==============
with st.sidebar:
    st.markdown("## 🌸 BYOP — Bring Your Own Pollen")
    st.caption("Optional. Provide your own Pollinations pollen to use paid models or higher limits.")
    st.session_state.byop_token = st.text_input(
        "Pollen token",
        value=st.session_state.byop_token,
        type="password",
        help=f"Leave blank to use the free default token ({DEFAULT_TOKEN}).",
    )
    st.session_state.byop_referrer = st.text_input(
        "Referrer / app name",
        value=st.session_state.byop_referrer,
        help="Optional referrer string passed with each request (for app attribution).",
    )
    st.markdown("---")
    st.markdown(note_source_label())

# ============== MAIN LAYOUT ==============
st.markdown(
    "<h1 style='text-align:center'>📚 StudyBuddy</h1>"
    "<p style='text-align:center; color:#94a3b8'>"
    "AI learner assistant — turn your notes into infographics, simple explanations, "
    "cheat sheets, and study timelines. Powered by Pollinations.</p>",
    unsafe_allow_html=True,
)

# ---------- Tabs ----------
tab_upload, tab_infographic, tab_eli5, tab_cheat, tab_timeline = st.tabs([
    "📤 Upload Notes",
    "🖼️ Infographic",
    "🧒 Explain Like I'm 5",
    "📋 Cheat Sheet",
    "📅 Study Timeline",
])

# ============== TAB: UPLOAD ==============
with tab_upload:
    st.subheader("Upload your study notes")
    st.caption("Supports .txt, .md, .pdf, .docx")
    uploaded = st.file_uploader(
        "Choose a file",
        type=["txt", "md", "pdf", "docx"],
        label_visibility="collapsed",
    )
    if uploaded is not None:
        text = extract_text(uploaded)
        if text:
            st.session_state.notes_text = text
            st.success(f"Loaded **{uploaded.name}** ({len(text.split())} words).")
        else:
            st.error("Could not extract text from that file type.")

    st.markdown("---")
    st.markdown("Or paste / edit notes directly:")
    edited = st.text_area(
        "Notes",
        value=st.session_state.notes_text,
        height=240,
        label_visibility="collapsed",
    )
    if edited != st.session_state.notes_text:
        st.session_state.notes_text = edited

# ============== TAB: INFOGRAPHIC ==============
with tab_infographic:
    st.subheader("Infographic from your notes")
    st.caption("Generated with the zimage model.")
    topic = st.text_input("Optional topic / title to focus the infographic", key="ig_topic")
    if st.button("🎨 Generate Infographic", type="primary"):
        if ensure_notes():
            with st.spinner("Generating infographic…"):
                url = generate_infographic(st.session_state.notes_text, topic=topic)
            st.session_state.infographic_url = url

    if st.session_state.infographic_url:
        st.image(st.session_state.infographic_url, caption="AI-generated infographic", use_container_width=True)
        st.markdown(f"[↗️ Open image in new tab]({st.session_state.infographic_url})")

# ============== TAB: ELI5 ==============
with tab_eli5:
    st.subheader("Explain Like I'm 5")
    st.caption("Toggle to simplify any dense paragraph into elementary terms (openai-fast).")
    if ensure_notes():
        # split into paragraphs and render a toggle button per paragraph
        paragraphs = [p.strip() for p in st.session_state.notes_text.split("\n\n") if p.strip()]
        for i, para in enumerate(paragraphs[:30]):  # cap to avoid huge pages
            st.markdown(f"**Paragraph {i+1}**")
            st.info(para[:500] + ("…" if len(para) > 500 else ""))
            col1, col2 = st.columns([1, 3])
            with col1:
                if st.button("🧒 Simplify", key=f"eli5_btn_{i}"):
                    with st.spinner("Simplifying…"):
                        result = explain_like_im_five(para)
                    if result:
                        st.session_state.eli5_results[i] = result
                        st.rerun()
            with col2:
                if i in st.session_state.eli5_results:
                    st.success(st.session_state.eli5_results[i])
            st.markdown("---")

# ============== TAB: CHEAT SHEET ==============
with tab_cheat:
    st.subheader("Single-page cheat sheet")
    st.caption("Compresses your document into a markdown grid of core concepts (openai-fast).")
    if st.button("📋 Create Cheat Sheet", type="primary"):
        if ensure_notes():
            with st.spinner("Compressing notes…"):
                sheet = create_cheatsheet(st.session_state.notes_text)
            if sheet:
                st.session_state.cheatsheet_result = sheet

    if st.session_state.cheatsheet_result:
        st.markdown(st.session_state.cheatsheet_result)

# ============== TAB: STUDY TIMELINE ==============
with tab_timeline:
    st.subheader("Pre-made study timeline")
    st.caption("Generates a spaced-repetition schedule leading up to your exam date (openai-fast).")
    exam_date = st.date_input("Exam date", value=None)
    if st.button("📅 Generate Timeline", type="primary"):
        if not ensure_notes():
            st.warning("Please upload notes or paste text first.")
        elif exam_date is None:
            st.warning("Please pick an exam date.")
        else:
            with st.spinner("Building spaced-repetition schedule…"):
                schedule = build_study_timeline(
                    st.session_state.notes_text,
                    exam_date.strftime("%Y-%m-%d"),
                )
            if schedule:
                st.session_state.timeline_result = schedule

    if st.session_state.timeline_result:
        st.markdown(st.session_state.timeline_result)

# ============== FOOTER ==============
st.markdown("---")
st.markdown(
    "<p style='text-align:center;color:#94a3b8'>"
    "Made with ❤️ for students | Powered by "
    "<a href='https://pollinations.ai'>Pollinations.AI 🌸</a>"
    "</p>",
    unsafe_allow_html=True,
)
