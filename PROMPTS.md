# Team Prompts

## Arpit — Member 1, Insights Dashboard and integration

### Prompt 1 — Split P4 across five people

> now divide it as we are the group of 5 people so i want full build of everything prompts and everything i should send to my team

I used the P4 data pack to start the team handoff. I verified the CSV had 200 rows, 5 blank comments, 195 nonblank comments, and 32 distinct nonblank texts. That gave us four batches of up to eight unique texts and separate row-level dashboard counts.

### Prompt 2 — Use the team plan and build the starter first

> now let's move ahead with this plan first and specify our role

I used Prompt 1 of the shared P4 team plan as the build brief. My part was the Flask app factory, SQLite schema and connection, shared constants, overview counts, and starter routes for all five screens. I checked the five pages with Flask's test client and verified the overview totals with a test database seeded from the supplied CSV. The Data owner will replace the importer and filter stubs before the five dashboard charts are connected.

### Prompt 3 — Use our own branch before pushing

> also create our own branch before pushing yk

I used `arpit/dashboard-integration` and based it on the team's existing project structure. I reviewed the staged paths, pushed starter commit `e024e90`, and verified that the local branch and its GitHub upstream pointed to that commit.

### AI mistake I corrected

The first AI-generated handoff proposed `neutral` as a sentiment label and a separate mismatch screen. The approved P4 plan specifies `positive`, `negative`, and `mixed`, with rating mismatches shown in Comment Explorer. I used those three labels in the shared constants and SQLite constraint and wired the five routes named in the approved plan. I verified that SQLite accepts `mixed` and rejects `neutral`, and checked that all five approved page routes load.
