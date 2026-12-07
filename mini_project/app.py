import json
import os
import re
from pathlib import Path

import pandas as pd
import streamlit as st
from groq import Groq

st.set_page_config(page_title="Library Catalogue Search Assistant", page_icon="📚", layout="wide")
ROOT = Path(__file__).parent
DATA = ROOT / "data" / "dataset.json"
COLS = ["book_id", "title", "author", "subject", "level", "copies_available", "shelf"]
LEVELS = ["Beginner", "Intermediate", "Advanced"]
MODEL = "openai/gpt-oss-20b"


def api_key():
    try:
        key = st.secrets.get("GROQ_API_KEY")
    except Exception:
        key = None
    key = key or os.getenv("GROQ_API_KEY")
    if not key or key.strip() in {"", "paste_your_groq_api_key_here"}:
        return None
    return key.strip()


def ask_groq(system, payload):
    key = api_key()
    if not key:
        raise RuntimeError("Add your Groq key to .streamlit/secrets.toml before using AI.")
    response = Groq(api_key=key).chat.completions.create(
        model=MODEL, temperature=0, response_format={"type": "json_object"},
        messages=[{"role": "system", "content": system},
                  {"role": "user", "content": json.dumps(payload, ensure_ascii=False)}])
    text = response.choices[0].message.content or ""
    text = re.sub(r"^\`\`\`(?:json)?\s*|\s*\`\`\`$", "", text.strip(), flags=re.I)
    return json.loads(text)


def read_catalogue(upload):
    if upload is None:
        return pd.DataFrame(json.loads(DATA.read_text(encoding="utf-8")))
    if upload.name.lower().endswith(".csv"):
        return pd.read_csv(upload)
    data = json.load(upload)
    if isinstance(data, dict):
        data = data.get("books", data.get("data", []))
    if not isinstance(data, list):
        raise ValueError("JSON must contain a list of book records.")
    return pd.DataFrame(data)


def validate(df):
    missing = [x for x in COLS if x not in df.columns]
    if missing:
        raise ValueError("Missing required fields: " + ", ".join(missing))
    if df.empty:
        raise ValueError("The catalogue is empty.")
    if df["book_id"].isna().any() or df["book_id"].astype(str).duplicated().any():
        raise ValueError("Each book must have a unique book_id.")
    for field in ["title", "author", "subject", "level", "shelf"]:
        if df[field].isna().any() or df[field].astype(str).str.strip().eq("").any():
            raise ValueError(f"Every book needs a value for {field}.")
    count = pd.to_numeric(df["copies_available"], errors="coerce")
    if count.isna().any() or (count < 0).any():
        raise ValueError("copies_available must be a non-negative number.")
    df = df.copy()
    df["book_id"] = df["book_id"].astype(str)
    df["copies_available"] = count.astype(int)
    df["level"] = df["level"].astype(str).str.title()
    if not set(df["level"]).issubset(set(LEVELS)):
        raise ValueError("level must be Beginner, Intermediate, or Advanced.")
    return df


st.title("📚 Library Catalogue Search Assistant")
st.write("Describe what you need. Search filters use the uploaded catalogue, and availability comes from its copy counts.")
upload = st.file_uploader("Upload a JSON or CSV catalogue", type=["json", "csv"])
load_sample = st.checkbox("Load sample data from data/dataset.json automatically", value=upload is None)
try:
    if load_sample:
        books = validate(read_catalogue(None))
    elif upload is not None:
        books = validate(read_catalogue(upload))
    else:
        raise ValueError("Upload a JSON/CSV file or select the sample dataset.")
except Exception as error:
    st.error(f"Catalogue error: {error}")
    st.stop()

st.subheader("Catalogue preview")
st.dataframe(books[COLS], width="stretch", hide_index=True)
subjects = sorted(books["subject"].unique().tolist())
st.caption(f"{books.shape[0]} records · {(books['copies_available'] > 0).sum()} titles with at least one copy")
query = st.text_input("What are you looking for?", placeholder="A beginner book on databases available now")

if st.button("Understand request", type="primary", disabled=not query.strip()):
    st.session_state.pop("found", None)
    try:
        parsed = ask_groq(
            "Extract filters and an optional exact title or author phrase. Return JSON with exactly subject, level, availability, title_search. "
            "subject must be one exact supplied subject or null; correct an obvious misspelling to the closest supplied subject. "
            "level must be Beginner, Intermediate, Advanced, or null. Set availability to available only if the request explicitly asks for available, in-stock, or on-shelf copies; "
            "set reserve_only only if it explicitly asks for unavailable or reserve-only books; otherwise set any. "
            "Set title_search to a short phrase only when the student names a particular title or author; otherwise null. Never invent subjects or catalogue records.",
            {"request": query, "subjects": subjects, "levels": LEVELS})
        parsed["subject"] = parsed.get("subject") if parsed.get("subject") in subjects else None
        parsed["level"] = parsed.get("level") if parsed.get("level") in LEVELS else None
        parsed["availability"] = parsed.get("availability") if parsed.get("availability") in {"available", "reserve_only", "any"} else "any"
        title_search = parsed.get("title_search")
        parsed["title_search"] = str(title_search).strip() if title_search else None
        st.session_state["filters"] = parsed
        st.session_state["query"] = query
    except Exception as error:
        st.error(f"Could not interpret the request: {error}")

if "filters" in st.session_state:
    filt = st.session_state["filters"]
    a, b, c = st.columns(3)
    with a:
        subject = st.selectbox("Subject", ["Any subject"] + subjects,
                               index=(["Any subject"] + subjects).index(filt["subject"]) if filt["subject"] else 0)
    with b:
        level = st.selectbox("Level", ["Any level"] + LEVELS,
                             index=(["Any level"] + LEVELS).index(filt["level"]) if filt["level"] else 0)
    with c:
        avail_options = ["Any availability", "Available now", "Reserve only"]
        avail_values = {"any": "Any availability", "available": "Available now", "reserve_only": "Reserve only"}
        availability = st.selectbox("Availability", avail_options, index=avail_options.index(avail_values[filt["availability"]]))
    title_search = st.text_input("Title or author (optional)", value=filt["title_search"] or "")
    if st.button("Search catalogue"):
        found = books.copy()
        if subject != "Any subject":
            found = found[found["subject"] == subject]
        if level != "Any level":
            found = found[found["level"] == level]
        if availability == "Available now":
            found = found[found["copies_available"] > 0]
        elif availability == "Reserve only":
            found = found[found["copies_available"] == 0]
        if title_search.strip():
            title_match = found["title"].astype(str).str.contains(title_search.strip(), case=False, regex=False, na=False)
            author_match = found["author"].astype(str).str.contains(title_search.strip(), case=False, regex=False, na=False)
            found = found[title_match | author_match]
        st.session_state["found"] = found.reset_index(drop=True)

if "found" in st.session_state:
    found = st.session_state["found"]
    if found.empty:
        st.warning("No books match. Try a broader filter.")
        try:
            related = ask_groq("Suggest up to three related subjects from the supplied list. Return JSON with a subjects array using exact names only.",
                               {"request": st.session_state.get("query", query), "subjects": subjects})
            suggestions = [x for x in related.get("subjects", []) if x in subjects][:3]
            if suggestions:
                st.write("Related subjects to try: " + ", ".join(suggestions))
        except Exception:
            st.caption("Try another subject, level, or availability option.")
    else:
        reasons = {}
        try:
            prompt_rows = found[["book_id", "title", "author", "subject", "level"]].to_dict("records")
            desc = ask_groq("Write a brief reason each supplied book fits the request. Return JSON with results, each having book_id and reason. Use supplied IDs only. Do not mention availability.",
                            {"request": st.session_state.get("query", query), "books": prompt_rows})
            valid_ids = set(found["book_id"])
            reasons = {str(x.get("book_id")): str(x.get("reason", "")).strip()
                       for x in desc.get("results", []) if str(x.get("book_id")) in valid_ids and x.get("reason")}
        except Exception as error:
            st.warning(f"AI descriptions are unavailable: {error}")
        shown = found.copy()
        shown["availability"] = shown["copies_available"].map(lambda n: "Reserve only" if n == 0 else f"Available ({n} copies)")
        shown["why_it_fits"] = shown["book_id"].map(lambda x: reasons.get(x, "Matches the selected catalogue filters."))
        st.subheader(f"{shown.shape[0]} matching books")
        st.dataframe(shown[["title", "author", "shelf", "availability", "why_it_fits"]],
                     width="stretch", hide_index=True)
        st.caption("The app calculates availability from copies_available. The AI does not decide whether a book is in stock.")
