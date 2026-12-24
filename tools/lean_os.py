#!/usr/bin/env python3
"""lean-os: validate and append Lean Multi-Agent OS log entries.

Zero dependencies (Python 3.8+ standard library only).

Commands
  init      BOARD                         Create a fresh shared status board from the bundled template.
  standup   BOARD --agent A --safety S --quality Q --delivery D [--waste W] [--evening] [--date D]
  andon     BOARD --agent A --issue I --action X [--mission M] [--status HALTED|FIXED] [--fix F]
  verify    BOARD --checker C --owner O --deliverable X --result "Pass" | "Defect found: ..."
  pilot     BOARD --agent A --rule R [--worked W] [--broke B] [--recommendation X]
  validate  BOARD                         Check every entry in every known log section.
  summary   BOARD                         One-screen count of entries per log.

Add --dry-run to any append command to print the entry without writing it.
Exit codes: 0 ok, 1 validation failed, 2 usage/format error.
"""
import argparse
import datetime as dt
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, "..", "templates", "shared-status-board.md")

DATE = r"\d{4}-\d{2}-\d{2}"
TIME = r"\d{2}:\d{2}"
TICK = chr(96)

SECTIONS = {
    "morning": "## Daily 7 AM Standup Log",
    "evening": "## Daily 5 PM Evening SQD Wrap-Up",
    "andon": "## Andon Cord Log",
    "verify": "## Cross-Verification Log",
    "signoff": "## Sign-Off Log",
    "pilot": "## Pilot Log",
    "capa": "## DMAIC / RCA / 8D-CAPA Log",
    "offline": "## Offline Queue",
    "flag": "## Flag-and-Wait Queue",
    "tpm": "## TPM Maintenance Log",
}

PATTERNS = {
    "morning": re.compile(r"^" + DATE + r" \| [^|]+ \| Safety: [^|]+ \| Quality: [^|]+ \+ Waste: [^|]+ \| Delivery: [^|]+$"),
    "evening": re.compile(r"^" + DATE + r" \| [^|]+ \| Safety: [^|]+ \| Quality: [^|]+ \| Delivery: [^|]+$"),
    "andon_alert": re.compile(r"^ANDON \| [^|]+ \| [^|]+ \| [^|]+$"),
    "andon": re.compile(r"^" + DATE + r"( " + TIME + r")? \| [^|]+ \| [^|]+ \| [^|]+ \| (HALTED|FIXED) \| [^|]+$"),
    "verify": re.compile(r"^" + DATE + r" \| [^|]+ -> [^|]+ \| [^|]+ \| (Pass|Defect found.*)$"),
    "signoff": re.compile(r"^" + DATE + r"( " + TIME + r")? \| [^|]+ \| [^|]+ \| [^|]+ \| (PASS|BLOCK)\b.*$"),
    "pilot": re.compile(r"^" + DATE + r" \| [^|]+ \| [^|]+ \| [^|]+ \| [^|]+ \| [^|]+$"),
    "capa": re.compile(r"^" + DATE + r"( ~?[^|]*)? \| [^|]+ \| (RCA|DMAIC|8D-CAPA) \| [^|]+ \| [^|]+ \| [^|]+$"),
    "offline": re.compile(r"^" + DATE + r"( " + TIME + r")? \| [^|]+ \| [^|]+ \| [^|]+ \| [^|]+$"),
    "flag": re.compile(r"^" + DATE + r" \| [^|]+ \| [^|]+ \| Status: .+$"),
}

FIELD_LIMIT = 160  # keep entries to one short line; longer fields get a warning


class FormatError(Exception):
    pass


def today():
    return dt.date.today().isoformat()


def clean(value, name):
    """Normalize one field: single line, no pipe characters, not empty."""
    if value is None:
        raise FormatError(name + " is required")
    v = " ".join(str(value).split())
    if not v:
        raise FormatError(name + " is empty")
    if "|" in v:
        raise FormatError(name + " may not contain '|' (it separates fields)")
    return v


def check_date(value):
    try:
        dt.date.fromisoformat(value)
    except ValueError:
        raise FormatError("date must be YYYY-MM-DD, got " + repr(value))
    return value


def read_board(path):
    if not os.path.exists(path):
        raise FormatError("board not found: " + path + " (run: lean_os.py init " + path + ")")
    with open(path, encoding="utf-8") as f:
        return f.read().splitlines()


def section_bounds(lines, heading):
    start = None
    for i, line in enumerate(lines):
        if line.strip() == heading:
            start = i
            break
    if start is None:
        raise FormatError("section not found: " + heading)
    end = len(lines)
    for j in range(start + 1, len(lines)):
        if lines[j].startswith("## ") or lines[j].startswith("# ") or lines[j].strip() == "---":
            end = j
            break
    return start, end


def append_entry(path, heading, entry, dry_run=False):
    lines = read_board(path)
    start, end = section_bounds(lines, heading)
    insert_at = start + 1
    for j in range(start + 1, end):
        if lines[j].strip():
            insert_at = j + 1
    if dry_run:
        print("[dry-run] " + entry)
        return
    lines.insert(insert_at, "- " + TICK + entry + TICK)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    os.replace(tmp, path)
    print("appended to " + heading + ":")
    print("  " + entry)


def warn_long(fields):
    for name, v in fields:
        if len(v) > FIELD_LIMIT:
            print("warning: " + name + " is " + str(len(v)) + " chars; keep it to one short line", file=sys.stderr)


def entry_text(line):
    """Return the entry payload of a log line, or None if the line is not an entry."""
    s = line.strip()
    if s.startswith("- "):
        s = s[2:].strip()
    if len(s) > 1 and s.startswith(TICK) and s.endswith(TICK):
        s = s[1:-1].strip()
    if s.startswith("|"):
        cells = [c.strip() for c in s.strip("|").split("|")]
        if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
            return None  # table separator
        if cells and not re.match(r"^" + DATE, cells[0]):
            return None  # table header
        return " | ".join(cells)
    if re.match(r"^" + DATE, s) or s.startswith("ANDON |"):
        return s
    return None


def validate_board(path):
    lines = read_board(path)
    problems = []
    counts = {}
    andon_by_day = {}
    for key, heading in SECTIONS.items():
        try:
            start, end = section_bounds(lines, heading)
        except FormatError:
            continue
        n = 0
        for j in range(start + 1, end):
            e = entry_text(lines[j])
            if e is None:
                continue
            n += 1
            if key == "andon":
                ok = PATTERNS["andon"].match(e) or PATTERNS["andon_alert"].match(e)
                m = re.match(r"^(" + DATE + ")", e)
                if m:
                    andon_by_day[m.group(1)] = andon_by_day.get(m.group(1), 0) + 1
            elif key == "tpm":
                ok = re.match(r"^" + DATE, e)
            else:
                ok = PATTERNS[key].match(e)
            if not ok:
                problems.append((j + 1, heading, e))
        counts[heading] = n
    return counts, problems, andon_by_day


def cmd_init(a):
    if os.path.exists(a.board) and not a.force:
        print("error: " + a.board + " already exists (use --force to overwrite)", file=sys.stderr)
        return 2
    shutil.copyfile(TEMPLATE, a.board)
    print("created " + a.board)
    return 0


def cmd_standup(a):
    date = check_date(a.date or today())
    agent = clean(a.agent, "agent")
    safety = clean(a.safety, "safety")
    quality = clean(a.quality, "quality")
    delivery = clean(a.delivery, "delivery")
    if a.evening:
        entry = date + " | " + agent + " | Safety: " + safety + " | Quality: " + quality + " | Delivery: " + delivery
        key = "evening"
    else:
        waste = clean(a.waste if a.waste is not None else "None", "waste")
        entry = (date + " | " + agent + " | Safety: " + safety + " | Quality: " + quality +
                 " + Waste: " + waste + " | Delivery: " + delivery)
        key = "morning"
    if not PATTERNS[key].match(entry):
        raise FormatError("entry does not match the SQD format")
    warn_long([("safety", safety), ("quality", quality), ("delivery", delivery)])
    append_entry(a.board, SECTIONS[key], entry, a.dry_run)
    return 0


def cmd_andon(a):
    agent = clean(a.agent, "agent")
    issue = clean(a.issue, "issue")
    action = clean(a.action, "action")
    alert = "ANDON | " + agent + " | " + issue + " | " + action
    now = dt.datetime.now()
    mission = clean(a.mission or issue, "mission")
    fix = clean(a.fix or "Pending", "fix")
    row = now.strftime("%Y-%m-%d %H:%M") + " | " + agent + " | " + mission + " | " + issue + " | " + a.status + " | " + fix
    print(alert)
    append_entry(a.board, SECTIONS["andon"], row, a.dry_run)
    _, _, by_day = validate_board(a.board)
    if not a.dry_run and by_day.get(now.strftime("%Y-%m-%d"), 0) > 3:
        print("NOISE-THROTTLE: more than 3 Andons today; pause non-critical Andons and report the pattern in the evening wrap-up.")
    return 0


def cmd_verify(a):
    date = check_date(a.date or today())
    checker = clean(a.checker, "checker")
    owner = clean(a.owner, "owner")
    deliverable = clean(a.deliverable, "deliverable")
    result = clean(a.result, "result")
    if not (result == "Pass" or result.startswith("Defect found")):
        raise FormatError('result must be "Pass" or start with "Defect found"')
    entry = date + " | " + checker + " -> " + owner + " | " + deliverable + " | " + result
    append_entry(a.board, SECTIONS["verify"], entry, a.dry_run)
    if result != "Pass":
        print("ANDON | " + checker + " | Defect in " + deliverable + " | " + owner + ": stop and fix before resubmitting")
    return 0


def cmd_pilot(a):
    date = check_date(a.date or today())
    entry = " | ".join([
        date, clean(a.agent, "agent"), clean(a.rule, "rule"),
        clean(a.worked or "TBD", "worked"), clean(a.broke or "TBD", "broke"),
        clean(a.recommendation or "Evaluate after 7 days", "recommendation"),
    ])
    append_entry(a.board, SECTIONS["pilot"], entry, a.dry_run)
    return 0


def cmd_validate(a):
    counts, problems, by_day = validate_board(a.board)
    total = sum(counts.values())
    for heading, n in counts.items():
        print("%4d  %s" % (n, heading))
    for day, n in sorted(by_day.items()):
        if n > 3:
            print("note: %d Andons on %s (noise threshold is 3/day)" % (n, day))
    if problems:
        print("\n%d malformed entries:" % len(problems))
        for ln, heading, e in problems:
            print("  line %d in %s: %s" % (ln, heading, e))
        return 1
    print("\nOK: %d entries, all formats valid." % total)
    return 0


def cmd_summary(a):
    counts, problems, by_day = validate_board(a.board)
    width = max(len(h) for h in counts) if counts else 10
    print("LEAN OS BOARD SUMMARY")
    for heading, n in counts.items():
        bar = "#" * min(n, 30)
        print("%-*s  %3d  %s" % (width, heading, n, bar))
    print("Malformed entries: %d" % len(problems))
    return 0


def build_parser():
    p = argparse.ArgumentParser(prog="lean_os.py", description="Validate and append Lean Multi-Agent OS log entries.")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("init", help="create a fresh board")
    s.add_argument("board")
    s.add_argument("--force", action="store_true")
    s.set_defaults(func=cmd_init)

    s = sub.add_parser("standup", help="append an SQD standup line")
    s.add_argument("board")
    s.add_argument("--agent", required=True)
    s.add_argument("--safety", required=True)
    s.add_argument("--quality", required=True)
    s.add_argument("--delivery", required=True)
    s.add_argument("--waste", default=None, help='morning only; defaults to "None"')
    s.add_argument("--evening", action="store_true", help="write to the evening wrap-up instead")
    s.add_argument("--date")
    s.add_argument("--dry-run", action="store_true")
    s.set_defaults(func=cmd_standup)

    s = sub.add_parser("andon", help="raise an Andon Cord alert and log it")
    s.add_argument("board")
    s.add_argument("--agent", required=True)
    s.add_argument("--issue", required=True)
    s.add_argument("--action", required=True)
    s.add_argument("--mission")
    s.add_argument("--status", choices=["HALTED", "FIXED"], default="HALTED")
    s.add_argument("--fix")
    s.add_argument("--dry-run", action="store_true")
    s.set_defaults(func=cmd_andon)

    s = sub.add_parser("verify", help="append a cross-verification row")
    s.add_argument("board")
    s.add_argument("--checker", required=True)
    s.add_argument("--owner", required=True)
    s.add_argument("--deliverable", required=True)
    s.add_argument("--result", required=True)
    s.add_argument("--date")
    s.add_argument("--dry-run", action="store_true")
    s.set_defaults(func=cmd_verify)

    s = sub.add_parser("pilot", help="append a 7-day pilot row")
    s.add_argument("board")
    s.add_argument("--agent", required=True)
    s.add_argument("--rule", required=True)
    s.add_argument("--worked")
    s.add_argument("--broke")
    s.add_argument("--recommendation")
    s.add_argument("--date")
    s.add_argument("--dry-run", action="store_true")
    s.set_defaults(func=cmd_pilot)

    s = sub.add_parser("validate", help="check every log entry's format")
    s.add_argument("board")
    s.set_defaults(func=cmd_validate)

    s = sub.add_parser("summary", help="one-screen entry counts")
    s.add_argument("board")
    s.set_defaults(func=cmd_summary)
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except FormatError as e:
        print("error: " + str(e), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
