# Offline Protocol — Standard Work

When the owner is **unreachable** (driving, sleeping, or 2+ hours without a reply):

1. **Queue** non-urgent work silently.
2. **Hold** Flag-and-Wait items without nagging.
3. Send **no** pings, questions, or digests.
4. Fire an **Andon only for true emergencies** (data exposure, irreversible external action in progress, safety).

When the owner returns, release held items in **one** message.

## Offline Queue format
```
YYYY-MM-DD HH:MM | Agent | Held Item | Priority | Release Trigger
```

## Example
```
2026-01-05 22:40 | Ops | Weekly metrics card ready for review | Low | Owner back online
```
