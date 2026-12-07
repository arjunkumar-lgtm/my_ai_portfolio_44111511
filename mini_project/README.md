# Library Catalogue Search Assistant

A one-file Streamlit app with Pandas catalogue filtering and Groq AI request parsing.

## Problem & 100-Item JSON Dataset Source

The app helps students find books by subject, level, and availability. The sample dataset has 100 records. Titles and authors identify published books; IDs, levels, shelf codes, and copy counts are sample catalogue data. No ISBNs or personal data are included.

`data/dataset.json` is the default dataset. `data/library_catalogue.csv` is also provided. Rebuild the JSON with `python generate_data.py`. Required fields: book_id, title, author, subject, level, copies_available, shelf.

## AI Workflow (JSON Extraction -> Pandas Filter -> Groq Output -> ID Check)

Groq extracts subject, level, availability, and an optional exact title or author phrase as JSON. The student can edit filters. Pandas filters the records. Groq receives only filtered book details for short descriptions, and Python verifies every returned ID. Copy counts and availability labels always come from the dataset.

## Model Used

`openai/gpt-oss-20b` via the Groq API.

## Test Results Summary

All ten guide test inputs were run with the sample catalogue. Seven passed on the first run. Three extraction cases initially failed; after the prompt improvement, all three passed their re-tests. See test-log.md for details.

## Prompt Improvement & Re-test

Clarified the availability default and correction of obvious subject misspellings. The three failed cases passed after the change; details are recorded in test-log.md.

## Responsible AI Checks

- Titles, authors, shelves, and stock counts come from the catalogue.
- AI result IDs are checked against filtered rows.
- The AI is not sent copy counts and does not determine availability.
- Invalid files and API errors receive clear messages.
- The real API key stays in the local secrets file, which Git ignores.

## Run Locally

1. Open this folder in VS Code.
2. Run `pip install -r requirements.txt`.
3. Put your Groq key in `.streamlit/secrets.toml`:
   ```toml
   GROQ_API_KEY = "your_actual_groq_key"
   ```
4. Run `streamlit run app.py`.

Never upload `.streamlit/secrets.toml`. The secrets file is excluded by `.gitignore`. Keep it off GitHub.

## Deploy to GitHub and Streamlit Community Cloud

1. Create a GitHub repository and upload the project files. Do not upload `.streamlit/secrets.toml`; `.gitignore` excludes it.
2. In Streamlit Community Cloud, create an app from that repository and select `app.py`.
3. Open the app's Advanced settings and add `GROQ_API_KEY = "your_actual_groq_key"` in Secrets. Never put the real key in GitHub or `app.py`.
4. Deploy the app and copy its public URL into the section below.

## Live App Link

Not deployed yet. Add the Streamlit Community Cloud URL here after deployment.
