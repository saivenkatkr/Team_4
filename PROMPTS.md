# Team Prompts

## Arpit — Member 1, Insights Dashboard and integration

### Prompt 1 — Translate the P4 requirements into five module assignments

> now divide it as we are the group of 5 people so i want full build of everything prompts and everything i should send to my team

**Engineering rewrite**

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

> now let's move ahead with this plan first and specify our role

**Engineering rewrite**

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

> also create our own branch before pushing yk

**Engineering rewrite**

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
