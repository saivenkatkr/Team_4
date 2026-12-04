# QuickBite Voice of Customer

P4 team project for exploring the supplied QuickBite feedback, analysing sentiment and themes, and producing an executive summary. Use the organiser's source for the dataset and project rules.

## Run locally on Windows

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (-not (Test-Path -LiteralPath '.env')) { Copy-Item -LiteralPath '.env.example' -Destination '.env' }
.\.venv\Scripts\python.exe -m flask --app app:create_app run
```

Open [the local app](http://127.0.0.1:5000/). Set your Gemini and Groq values in your local `.env` when the team provider service is integrated. The database is created in `instance/quickbite.db`.

After the Data owner merges the importer, use Upload & Analyse or import the CSV from the command line.

```powershell
.\.venv\Scripts\python.exe -m flask --app app:create_app import-feedback "PATH_TO_CUSTOMER_FEEDBACK_CSV"
```

The starter has five routes, the shared SQLite schema and the dashboard overview counts. The feature owner implements the service and screen behind each placeholder.

## Team ownership

| Member | GitHub | Screen and shared responsibility |
| --- | --- | --- |
| Arpit | arpitKSi | Insights Dashboard, app factory, schema, configuration, stats and integration |
| Data owner | Add username | Comment Explorer, CSV importer and filters |
| Analysis owner | Add username | Upload & Analyse, batching, cache and validation |
| Themes owner | Add username | Themes, drill-down and optional Ask |
| Summary owner | Add username | Executive Summary, shared LLM client and slides |

Commit your work on your own branch. Use the team plan for shared contracts and capture your own AI prompts and corrections in `PROMPTS.md`.
