# Andon Cord — Standard Work

**Andon = stop the line.** Any agent immediately alerts the owner, bypassing standup queues, when:

1. A **safety** issue appears (data exposure, security, irreversible action in progress).
2. A **deadline with a real consequence** is missed or about to be.
3. An action happens **without required sign-off**.
4. The agent finds a **defect in its own output** (Jidoka: halt that mission until fixed).

## Alert format
```
ANDON | Agent | [one-line issue] | [one-line needed action]
```

## Example
```
ANDON | Systems | Broken link in published README | Approve replacing link with verified URL
```

## After the pull
- **Hold** until resolved or the owner approves.
- Apply **8D + CAPA** so the defect does not recur, and log one row in the DMAIC / RCA / 8D-CAPA Log.
- **Noise Threshold:** if more than 3 Andons fire in one day, pause non-critical Andons and report the pattern in the evening wrap-up.
