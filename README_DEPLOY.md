# Retail Data Pipeline Monitor

A Streamlit snapshot dashboard for the Retail Data Reliability & Analytics Platform.

## What it shows
- Source, accepted, quarantined, and deduplicated record counts
- Data-quality checks from `data_quality_report.csv`
- Quarantine and duplicate-review samples
- PostgreSQL star-schema design
- Validation coverage and known reporting limitation

## Important scope note
This is a **snapshot dashboard** built from exported CSV reports. It does not connect to a live PostgreSQL database, trigger ETL jobs, or display live load history. No database credentials are required.

The dashboard distinguishes:
- 541,909 source rows
- 541,907 rows accepted by the cleaning step
- 2 quarantined rows
- 5,268 duplicate candidates held for review
- 536,641 rows in the deduplicated output

Duplicate candidates are not automatically treated as erroneous business transactions.

## Run locally
From this folder:

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud
1. Add `app.py`, `requirements.txt`, and the `data/` folder to your GitHub repository.
2. Do not upload `.env`, database passwords, the raw Excel dataset, or your virtual environment.
3. Open https://share.streamlit.io/ and sign in with GitHub.
4. Create an app and select your repository, branch, and `app.py`.
5. Deploy. Use the generated `*.streamlit.app` URL as the deployed link.

## Validation note
The uploaded test file defines 12 test functions. The project's README states that 9 tests passed locally. This dashboard does not claim that all 12 have been run successfully; no test-result artifact was included in the ZIP.
