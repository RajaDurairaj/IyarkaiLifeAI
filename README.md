# Iyarkai Life AI
Prompt-based English/Tamil community food explorer.

## Windows local setup
1. Install Python 3.11 or 3.12 (recommended for dependency compatibility).
2. Obtain a Gemini API key at https://aistudio.google.com/apikey . Check model availability, quotas, data terms and billing before use.
3. Open PowerShell in this folder:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .streamlit\secrets.toml.example .streamlit\secrets.toml
notepad .streamlit\secrets.toml
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Paste your API key in the local secrets file. Never commit it. Change GEMINI_MODEL if the example model is unavailable. Search grounding is off by default because it may have separate quotas or charges; enable only after checking provider terms. Without grounding, reports are not live verified.

## Public deployment
Create a GitHub repository, upload this folder's contents (including .gitignore, excluding secrets.toml and .venv). Sign in at https://share.streamlit.io/ and create an app using app.py as entrypoint. Set the secrets in Advanced settings using the example TOML. Deploy and share the generated public URL. Check hosting and API terms first.

## Limits and safety
The default 50 uncached requests per rolling 24 hours is per running server process, resets on restart, and is not a billing guarantee. A 10-second per-session cooldown and one-day shared cache reduce load. Public anonymous access is vulnerable to abuse; set provider quotas, avoid enabling paid billing if zero cost is essential, and add stronger rate limiting before scaling. Cached food names and responses are shared across sessions; do not enter personal information. No database is used. The prompt is editable in system_prompt.txt. Traditional classifications and example thresholds require community expert review. AI reports may be inaccurate. Validate before public launch.

## Smoke test
Search Curry leaves, cucumber, முருங்கைக்கீரை, an ambiguous plant name and an inedible plant. Verify units, unknown pH handling, sources, Tamil output, safety warnings, download and quota errors. Live API testing requires your own key.
