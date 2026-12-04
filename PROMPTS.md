# Team Prompts

## Arpit — Member 1, Insights Dashboard and integration

### Prompt 1 — Translate the P4 requirements into five module assignments
```text
Read the P4 brief and inspect customer_feedback.csv with a CSV parser. Verify
the column names, number of rows and IDs, number of blank comments, and number
of distinct nonblank texts under the approved normalisation rule. Identify a
Hinglish example and a five-star complaint we can use in the demo.

Assign one person to each required screen. For every assignment, give the
route, owned files, inputs, outputs, shared dependencies, and one acceptance
test. Mark any missing requirements as assumptions and reconcile them with the
approved team plan before coding.

Budget classification calls by distinct uncached text in batches of up to eight.
Keep counts by feedback row for the Dashboard, Themes, and Executive Summary.
State the order in which the five modules should be integrated and identify who
owns each interface that another teammate imports.
```

**Evidence.** The CSV contains 200 distinct feedback IDs, 5 blank comments, 195 nonblank rows, and 32 distinct nonblank texts. One successful sweep can process the 32 texts in four batches of eight, with cached results joined back to the 195 source rows. FB088 is a five-star Hinglish complaint and serves as a test case after live classification.

### Prompt 2 — Build and verify the Flask starter
```text
Use the approved P4 team plan as the build contract. Identify Member 1's screen,
shared files and dependent services, then implement the starter on our branch.

Add the Flask app factory, SQLite schema and per-request database connection,
shared constants, and navigation for /, /upload, /themes, /comments, and
/summary. Use contract-shaped placeholders for teammate services and routes.
Make each placeholder's owner and readiness clear. Keep credentials, the raw
CSV, and the runtime database outside the commit.

For the overview queries, count original feedback rows. Join cached results by
comment_key and the active analysis_version. Count blanks separately, exclude
them from pending analysis, and count a mismatch only when a five-star record
has negative sentiment for the active version. Keep filtered chart queries as
the next integration step after the Data owner's shared filters are available.

Verify that all five pages return HTTP 200, schema initialization is safe to run
twice, and the supplied data gives 200 total, 5 blank, and 195 valid rows in an
isolated test database. Check one known mismatch using a labelled test fixture.
Report the tests run, their results, and the pending integration work.
```

**Evidence.** Flask’s test client verified all five page routes. An isolated SQLite database seeded from the CSV verified the overview totals. Reopening that database retained the fixture result and its mismatch count. The importer, live classification, filtered charts, and summary generation are separate integration work.

### Prompt 3 — Publish a reviewed commit on the contribution branch
```text
Fetch the team repo and check for existing branches and local changes before
editing. Base arpit/dashboard-integration on the current team starter. Use my
repo-local GitHub author identity and preserve the team's existing files.

Before committing, review the changed paths, stage the intended files, run
git diff --cached --check, and confirm the staged list is free of credentials,
CSV inputs, virtual environments, and SQLite databases. Commit with a message
that describes the deliverable. Push arpit/dashboard-integration and verify
that HEAD and its upstream resolve to the same commit. Return the branch link
and commit ID.
```

**Evidence.** Starter commit `e024e90` was pushed to `arpit/dashboard-integration`. The local commit and its GitHub upstream matched, and the tracked paths excluded the local `.env`, CSV, and runtime database.

### AI review and correction

The first AI-generated handoff proposed `neutral` as a sentiment label and a separate mismatch screen. I checked that proposal against the approved P4 plan and corrected the shared constants, SQLite constraint, and route map. The app uses `positive`, `negative`, and `mixed`, and Comment Explorer owns the mismatch display.

I verified the correction by inserting `mixed` into a test database and checking that SQLite rejected `neutral` with a constraint error. I also verified that all five approved page routes load. The Explorer owner will verify the mismatch display once their screen is integrated.

## Sai Venkat — Member 5, Executive Summary and shared LLM client

### Prompt 1 — Understand the problem and split the work
```text
Explain the P4 problem statement clearly and what we have to build. Don't build until I say.
Then check whether the team handoff divides the work fairly between 5 members and meets every
requirement. Divide the work again so each member owns one official screen, and give each member
their files, prompts, and the imports/exports between files.
```
**Evidence.** The AI compared the handoff with the official brief and found gaps: the `neutral` label instead of `mixed`, no Themes screen, upload only through the CLI, and no copy/download on the summary. This became our team plan. Member 5 owns `services/llm.py`, `services/summary.py`, `routes/summary.py`, `templates/summary.html`, and `static/js/summary.js`.

### Prompt 2 — Shared LLM client (`services/llm.py`)
```text
Write generate_json(system, payload, purpose) -> (data, provider, model) using requests.
Gemini first, Groq as one fallback. 30s timeout. Retry once only when the reply is not valid
JSON. Turn every failure into LLMError(user_message, kind) for no_key / timeout / rate_limit /
bad_output / provider. Log each call to llm_calls. Never log or return API keys.
```
**Evidence.** Tests: with no key → friendly "No AI API key configured" (503); text or a list instead of a JSON object → `bad_output`; a fake key sent to the real Gemini endpoint → "Gemini rejected the API key"; both keys fake → fell back to Groq, then gave a clean error. Live Groq call: the Hinglish "bhai 1 ghanta lag gaya delivery mein, khana thanda tha" → negative; "Food was great but delivery was 30 minutes late" → mixed.

### Prompt 3 — Executive Summary with numbers that match the dashboard
```text
Build the Executive Summary. Code calculates every number with SQL over the same rows as the
dashboard (FROM_ANALYSED + active version): totals, sentiment %, mismatches, top 3 themes by
negative+mixed with top cities and sample comments with feedback IDs. The LLM only writes words.
Validate its JSON; reject any number that is not in the facts; retry once, then show an error.
Cache by sha256(facts + prompt version) so unchanged data makes 0 AI calls. Add Copy and Download (.md).
```
**Evidence.** End-to-end test on the real CSV (200 rows, 5 blank, 195 analysed, 5 mismatches): generate → 1 AI call; generate again → 0 new AI calls ("saved summary was reused"); every top-issue count equals an independent SQL count; sentiment counts sum to 195; download returns `quickbite_summary.md`; with a broken key the page shows "Groq rejected the API key" and keeps the last good report.

### AI review and correction
1. **Invented numbers.** An LLM can write a figure that sounds right but isn't in our data, which breaks the rule "every number matches the dashboard". I added `validate_report()`. It collects every number in the AI text and rejects any that is not in the facts. Test: a headline "Complaints rose 37.5% this quarter" was rejected with "it used numbers that are not in the facts: 37.5". The page also prints all figures from the facts, not from the AI text.
2. **Fragile template code.** The AI's first `summary.html` built the Upload link with a check on `url_for.__globals__`, which is fragile and hard to explain. I replaced it with a plain `/upload` link and re-ran the page test.
3. **Rejected suggestion.** I would reject any suggestion to call the AI on every page load or to drop the summary cache. That means extra rate-limit risk, different wording on every refresh, and numbers that are no longer tied to a saved snapshot.
