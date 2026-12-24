# Shared Status Board

A single shared markdown file where every agent logs its standup, alerts, checks, and decisions.
Each log is a `##` section. `lean_os.py` appends entries to the right section and validates their format.

## Session Continuity
*Top-of-file block, under 300 characters: active topic, decided vs. open, exact next action. Overwritten in place, never appended.*
- (a) Topic: —
- (b) Done: —
- (c) Next: —

## Daily 7 AM Standup Log
*Morning SQD format, strictly 1 short line per agent:* `YYYY-MM-DD | Agent | Safety: [one line] | Quality: [one line] + Waste: [observation or None] | Delivery: [one line]`
- `2026-01-05 | Systems | Safety: None | Quality: Checks passed + Waste: None | Delivery: On plan`
- `2026-01-05 | Ops | Safety: None | Quality: Checks passed + Waste: None | Delivery: On plan`
- `2026-01-05 | People | Safety: None | Quality: Checks passed + Waste: None | Delivery: On plan`

## Daily 5 PM Evening SQD Wrap-Up
*Evening SQD format, strictly 1 short line per agent:* `YYYY-MM-DD | Agent | Safety: [issues emerged today or None] | Quality: [closed today vs done-state] | Delivery: [rolls to tomorrow]`
- `2026-01-05 | Systems | Safety: None | Quality: 2 of 2 closed | Delivery: Docs polish`

## Andon Cord Log
*Immediate stop-the-line alert, bypasses standup:* `ANDON | Agent | [one-line issue] | [one-line needed action]`
*Log row format:* `YYYY-MM-DD HH:MM | Agent | Mission | Defect Detected | Status (HALTED/FIXED) | Self-Fix`
- `2026-12-24 16:19 | Ops | Demo link returned 404 | Demo link returned 404 | FIXED | Replaced with verified URL`

## Cross-Verification Log
*Second-agent spot-check before high-stakes output:* `YYYY-MM-DD | Checker -> Owner | Deliverable/Action | Pass / Defect found`
- `2026-01-05 | Ops -> Systems | Demo README | Pass`

## Sign-Off Log
*Hard gate before any external-facing send:* `YYYY-MM-DD HH:MM | Delivering Agent | Action/Target | Reviewer Agent | Sign-Off (PASS/BLOCK) | Note`

## Pilot Log
*New rule pilots on exactly ONE agent for 7 days:* `YYYY-MM-DD | Pilot Agent | Rule/Process | Worked | Broke | Recommendation`
- `2026-01-05 | Systems | WIP limit: max 2 active missions per agent | TBD | TBD | Evaluate after 7 days`

## DMAIC / RCA / 8D-CAPA Log
*Closeout gate for problem-solving and defect missions:* `YYYY-MM-DD | Agent | Type (RCA/DMAIC/8D-CAPA) | Root Cause | Fix & Prevention | Verified`

## Offline Queue
*Non-urgent items held while the owner is unreachable:* `YYYY-MM-DD HH:MM | Agent | Held Item | Priority | Release Trigger`

## Flag-and-Wait Queue
*External or irreversible actions waiting on the owner's yes:* `YYYY-MM-DD | Agent | Action prepared | Status: Waiting on Owner`

## TPM Maintenance Log
*Weekly preventive maintenance:* `YYYY-MM-DD | Scope | Actions Taken | Agents/Routines Verified | Issues`
