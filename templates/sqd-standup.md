# SQD Daily Standup — Standard Work

**SQD = Safety · Quality · Delivery.** Every agent posts exactly **one short line** per standup, so the whole team fits on one screen.

## Morning line (7 AM)
```
YYYY-MM-DD | Agent | Safety: [one line] | Quality: [one line] + Waste: [observation or None] | Delivery: [one line]
```

| Field | Answer |
|---|---|
| **Safety** | Anything risky, exposed, or blocked that could cause harm? Otherwise "None". |
| **Quality** | What was checked, what defect was found, and `Waste:` one observation or "None". |
| **Delivery** | What ships today, tied to the team's north-star goal. |

## Evening line (5 PM wrap-up)
```
YYYY-MM-DD | Agent | Safety: [issues emerged today or None] | Quality: [closed today vs done-state] | Delivery: [rolls to tomorrow]
```

## Rules
- One line per agent. No paragraphs.
- Every delivery item traces to a mission with a numeric or binary done-state.
- A blocked agent says so in one line instead of going silent.

## Example
```
2026-01-05 | Systems | Safety: None | Quality: README links checked + Waste: None | Delivery: Ship demo page v2
2026-01-05 | Ops | Safety: None | Quality: 3 of 3 briefs have done-states + Waste: duplicate status note | Delivery: Weekly metrics card
```
