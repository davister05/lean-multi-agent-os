# Cross-Verification Log — Standard Work

Before any agent delivers a **high-stakes output** (external email drafts, published pages, financial summaries, resumes, documents), a **second agent** spot-checks it against the mission's done-state.

## Format
```
YYYY-MM-DD | Checker -> Owner | Deliverable/Action | Pass / Defect found
```

## Rules
- Low-stakes internal work (drafts, research, formatting) skips verification.
- Any defect triggers the **Andon Cord**: stop and fix before resubmitting.

## External sends (sign-off gate)
Before ANY external-facing send, a second agent logs a sign-off. **No PASS row = no send.**

```
YYYY-MM-DD HH:MM | Delivering Agent | Action/Target | Reviewer Agent | Sign-Off (PASS/BLOCK) | Note
```

## Example
```
2026-01-05 | Ops -> Systems | Demo README | Pass
2026-01-05 10:12 | Systems | Publish demo page | Ops | PASS | Links verified live
```
