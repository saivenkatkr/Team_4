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

### Prompt 4 — Integrate the CSV importer and implement the dashboard charts
```text
Review Kapil's dataowner branch against the P4 contract. Confirm which services
are ready and preserve his commit history when merging them onto our branch.
Use the supplied CSV to test first import, repeated import, blank handling,
normalisation, invalid rows, and retention of existing analysis cache entries.

Build the five dashboard views from a single filtered analysed-row dataset.
Join cached results by comment key and current analysis version. Group by
sentiment, rating, month, city, and channel, and keep all five chart totals
consistent with the analysed count. Refresh the cards and all five charts when
the same filter request completes, and preserve the selection after refresh.
Keep the dashboard-local filter fallback limited to the period before the Data
owner finishes the shared filters and Comment Explorer.

Verify the dashboard with the supplied CSV and isolated classification fixtures.
Test a city filter, combined filters, no matching rows, and cache versioning.
Check the browser flow and provide readable counts when chart graphics are
unavailable. Publish the tested changes on arpit/dashboard-integration.
```

**Evidence.** Kapil's importer gave 200 rows, 5 blanks, 195 nonblank rows, and 32 distinct texts. Reimporting kept 200 records and preserved a cached fixture. With fixture analysis in an isolated database, all five chart totals matched the analysed count and a stale cache version contributed zero extra rows. Edge drew all five charts, changed them when Mumbai reduced the total to 35 source rows, and restored that filter on refresh. Blocking the Chart.js download produced five readable data tables.

### Prompt 5 — Verify main and switch the dashboard to shared filters
```text
Fetch Team_4 and prepare a merge of the dashboard contribution into the latest
main in a separate worktree. Verify the candidate with the supplied CSV and
isolated classification fixtures before pushing. Check all five dashboard
charts, the Mumbai filter, and refresh. Publish the verified merge, then pull
main again and confirm the published commit.

Review Kapil's completed shared filters and Comment Explorer. Preserve his
commits during integration. Use the same filter parser, SQL conditions, and
form in the dashboard. Remove the dashboard's temporary filter implementation
and keep the charts and totals on the same filtered data. Verify all five
routes plus an Explorer mismatch search and matching dashboard count. Keep
credentials, local data, and test fixtures outside Git.
```

**Evidence.** The first verified merge reached `main` at `fa5763c`, and a fresh pull confirmed it. After integrating Kapil's shared filters, all five routes returned HTTP 200. The FB088 fixture appeared in Comment Explorer's mismatch search and produced exactly one negative mismatch in the dashboard under the same filters. Edge redrew all five charts for Mumbai and preserved the filter after refresh.

### AI review and correction

The first AI-generated handoff proposed `neutral` as a sentiment label and a separate mismatch screen. I checked that proposal against the approved P4 plan and corrected the shared constants, SQLite constraint, and route map. The app uses `positive`, `negative`, and `mixed`, and Comment Explorer owns the mismatch display.

I verified the correction by inserting `mixed` into a test database and checking that SQLite rejected `neutral` with a constraint error. I also verified that all five approved page routes load. The Explorer owner will verify the mismatch display once their screen is integrated.

The first dashboard browser test timed out before reaching `/api/stats`. I explicitly associated each dashboard filter label with its control and reran the interaction. Edge selected the City control by name, received HTTP 200 for Mumbai, and updated all five views.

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




## Talelma Meghana – Themes Owner[member -4]

**Project:** QuickBite – Voice of Customer Analysis  
**Module:** Themes Dashboard and Theme Details  
**Branch:** `meghana/themes`

This document records the main AI prompts used during the development, implementation, and testing of the Themes module.

---

### Prompt 1: Implement the Themes Analytics Service

I am Member 4 – Themes Owner in the QuickBite Voice of Customer project.

Implement `services/themes.py` according to the team architecture and shared contracts.

Requirements:
- Implement `theme_counts(f=None)` to calculate the total, positive, negative, and mixed comment counts for every predefined theme.
- Implement `theme_comments(theme, f=None)` to retrieve comments belonging to a selected theme.
- Use the shared database schema and the analysed-comments filtering logic.
- Import and use the shared filtering functionality from `services/filters.py`.
- Include all predefined themes, even when their count is zero.
- Ensure that total = positive + negative + mixed for every theme.
- Sort themes by total comment count in descending order.
- Use parameterized SQL queries and handle invalid theme or sentiment values safely.
- Do not modify files owned by other team members.

Follow the existing project structure and coding conventions.

### Prompt 2: Implement the Themes Flask Routes

Implement `routes/themes.py` for the QuickBite Themes module.

Requirements:
- Create the `/themes` route for the main Themes dashboard.
- Create the `/themes/<theme>` route for individual theme details.
- Use the shared `parse_filters()` and `build_where()` functions from `services/filters.py`.
- Pass the selected filters to the Themes service functions.
- Validate theme names using the predefined themes in `config.py`.
- Return a 404 response for invalid theme names.
- Pass the required data to the corresponding Jinja templates.
- Ensure the routes work with the existing Flask application factory.
- Do not duplicate filtering logic or modify other team members' files.

### Prompt 3: Build the Themes Dashboard and Detail Pages

Develop the frontend for the Themes module using the existing Flask, Jinja, HTML, CSS, and JavaScript structure.

Files:
- `templates/themes.html`
- `templates/theme_detail.html`
- `static/js/themes.js`

Requirements:
- Create a Themes dashboard showing all predefined themes.
- Display total, positive, negative, and mixed comment counts.
- Include a horizontal bar chart using Chart.js.
- Display theme names, counts, and links to individual theme detail pages.
- Reuse the shared filter form and existing application layout.
- Create a theme detail page displaying comments associated with the selected theme.
- Show relevant comment information, sentiment badges, and mismatch indicators.
- Provide navigation back to the Themes dashboard and a link to the Comment Explorer with the selected theme filter.
- Ensure the pages are responsive and consistent with the existing application UI.
- Handle empty data gracefully.

### Prompt 4: Test, Debug, and Verify the Themes Module

Review and test the complete Themes module in the QuickBite Voice of Customer application.

Check the following:
1. The `/themes` dashboard loads successfully.
2. All predefined themes appear, including themes with zero comments.
3. Theme counts match the analysed comments in the database.
4. For each theme, total = positive + negative + mixed.
5. The horizontal bar chart displays the correct values.
6. Clicking a theme opens its corresponding detail page.
7. Invalid theme names return a 404 response.
8. Shared filters work correctly for city, channel, rating, sentiment, theme, and month.
9. The mismatch filter follows the agreed project rule: rating greater than or equal to the configured minimum rating and negative sentiment.
10. Theme detail pages display the correct comments and sentiment badges.
11. The application runs successfully using the Flask application factory.

Identify errors, explain their causes, and suggest minimal fixes without changing files owned by other team members.

---

## AI-Assisted Development Note

AI assistance was used for implementation guidance, code generation, debugging, and testing of the Themes module. The generated suggestions were reviewed and adapted to the existing project architecture and shared team contracts.

**Member responsibility:** Themes Dashboard (`/themes`), Theme Detail (`/themes/<theme>`), and the associated Themes service, routes, templates, and JavaScript.