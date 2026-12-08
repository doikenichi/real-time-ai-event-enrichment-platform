#!/usr/bin/env python3
"""Lab data: append-only CSV tables with a Table Schema each, and the tools around them.

The tables live in .lab/data/ and are described by .lab/data/datapackage.json, a
Frictionless Data Package (ADR-0015). Standard library only, so it runs anywhere.

    python3 scripts/labdata.py validate                      # every table against its schema
    python3 scripts/labdata.py validate --base origin/main   # ... and nothing changed, only appended
    python3 scripts/labdata.py append feedback day=4 challenge=A status=done minutes=40
    python3 scripts/labdata.py feedback --day 4              # asks the questions, appends the rows
    python3 scripts/labdata.py warmup --day 4 missed q3 q5 correct rest
    python3 scripts/labdata.py minutes --day 4               # timer minutes for a day
    python3 scripts/labdata.py due --on 2026-12-03           # warm-up topics due for review
    python3 scripts/labdata.py pace                          # pace factor per day, and the plan's average

Validation follows the Table Schema rules this repo uses: the header must list the
fields in order; types integer, number, string and datetime (ISO 8601 with a time zone);
constraints required, enum, minimum, maximum, minLength, maxLength, pattern (the whole
value must match) and unique; primary keys; foreign keys. A few rules that Table Schema
can't express (a session can't stop before it starts) are in ROW_RULES.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import re
import subprocess
import sys
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / ".lab" / "data"
INTERVALS = [1, 3, 7, 21, 60]  # spaced repetition: days until the next review, by level
Row = dict[str, object]


@dataclass(frozen=True)
class Problem:
    file: str
    line: int  # 1 is the header
    field: str
    message: str

    def __str__(self) -> str:
        where = self.file + (f", line {self.line}" if self.line else "") + (f", {self.field}" if self.field else "")
        return f"{where}: {self.message}"


@dataclass
class Table:
    name: str
    path: Path
    schema: dict[str, object]

    @property
    def fields(self) -> list[dict[str, object]]:
        return self.schema["fields"]  # type: ignore[return-value]

    @property
    def field_names(self) -> list[str]:
        return [str(f["name"]) for f in self.fields]


def load_package(data_dir: Path = DATA) -> dict[str, Table]:
    package = json.loads((data_dir / "datapackage.json").read_text())
    tables: dict[str, Table] = {}
    for resource in package["resources"]:
        schema = json.loads((data_dir / resource["schema"]).read_text())
        tables[resource["name"]] = Table(resource["name"], data_dir / resource["path"], schema)
    return tables


# ---------- values ----------

def parse_datetime(raw: str) -> datetime:
    moment = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    if moment.tzinfo is None:
        raise ValueError("needs a time zone, for example 2026-12-02T03:15:00Z")
    return moment


def parse(field: dict[str, object], raw: str) -> object:
    """Turn a CSV cell into a value, or raise ValueError with a message for the learner."""
    kind = field.get("type", "string")
    if kind == "integer":
        if not re.fullmatch(r"-?[0-9]+", raw):
            raise ValueError(f"'{raw}' is not a whole number")
        return int(raw)
    if kind == "number":
        try:
            return float(raw)
        except ValueError:
            raise ValueError(f"'{raw}' is not a number") from None
    if kind == "datetime":
        try:
            return parse_datetime(raw)
        except ValueError as error:
            raise ValueError(f"'{raw}' is not a date and time: {error}") from None
    return raw


def check_constraints(field: dict[str, object], value: object, raw: str) -> list[str]:
    rules: dict[str, object] = field.get("constraints", {})  # type: ignore[assignment]
    errors = []
    if "enum" in rules and value not in rules["enum"]:  # type: ignore[operator]
        errors.append(f"'{raw}' is not one of: {', '.join(map(str, rules['enum']))}")  # type: ignore[call-overload]
    if "minimum" in rules and value < rules["minimum"]:  # type: ignore[operator]
        errors.append(f"{raw} is below the minimum {rules['minimum']}")
    if "maximum" in rules and value > rules["maximum"]:  # type: ignore[operator]
        errors.append(f"{raw} is above the maximum {rules['maximum']}")
    if "minLength" in rules and len(raw) < rules["minLength"]:  # type: ignore[operator]
        errors.append(f"is shorter than {rules['minLength']} characters")
    if "maxLength" in rules and len(raw) > rules["maxLength"]:  # type: ignore[operator]
        errors.append(f"is longer than {rules['maxLength']} characters")
    if "pattern" in rules and not re.fullmatch(str(rules["pattern"]), raw):
        errors.append(f"'{raw}' doesn't match the pattern {rules['pattern']}")
    return errors


# ---------- reading and validating ----------

def read_rows(table: Table, text: str | None = None) -> tuple[list[str], list[dict[str, str]]]:
    if text is None:
        text = table.path.read_text(encoding="utf-8") if table.path.exists() else ""
    reader = csv.reader(io.StringIO(text))
    rows = list(reader)
    if not rows:
        return [], []
    header, merged_twice = rows[0], False
    body: list[list[str]] = []
    seen: set[tuple[str, ...]] = set()
    for row in rows[1:]:
        # A union merge of the same file with different line endings (Day 004) repeats
        # the header and then the rows above it. They are one row each, so read them once.
        # Nothing is removed from the file: it stays append-only.
        if row == header:
            merged_twice = True
            continue
        if merged_twice and tuple(row) in seen:
            continue
        seen.add(tuple(row))
        body.append(row)
    return header, [dict(zip(header, row + [""] * (len(header) - len(row)), strict=False)) for row in body]


def typed_rows(table: Table) -> list[Row]:
    """The table's rows with typed values (None for empty cells). Assumes the table is valid."""
    _, rows = read_rows(table)
    by_name = {str(f["name"]): f for f in table.fields}
    return [{k: (parse(by_name[k], v) if v != "" else None) for k, v in row.items() if k in by_name} for row in rows]


def rule_session_order(row: Row) -> str | None:
    start, stop = row.get("started_at"), row.get("stopped_at")
    if isinstance(start, datetime) and isinstance(stop, datetime) and stop < start:
        return "stopped_at is before started_at"
    return None


def rule_feedback_status(row: Row) -> str | None:
    if row.get("challenge") == "day":
        return "the day row has no status" if row.get("status") is not None else None
    if row.get("status") is None:
        return "a challenge row needs a status (done, partial, not-started or carried-over)"
    day_only = [name for name in ("energy", "warmup_minutes", "wishes") if row.get(name) is not None]
    return f"{', '.join(day_only)} belong on the day row" if day_only else None


ROW_RULES: dict[str, list[Callable[[Row], str | None]]] = {
    "sessions": [rule_session_order],
    "feedback": [rule_feedback_status],
}


def validate_table(table: Table, text: str | None = None) -> tuple[list[Problem], list[Row]]:
    problems: list[Problem] = []
    file = f".lab/data/{table.path.name}"
    header, rows = read_rows(table, text)
    if header != table.field_names:
        return [Problem(file, 1, "", f"the header must be: {','.join(table.field_names)}")], []
    typed: list[Row] = []
    seen_unique: dict[str, set[str]] = {}
    for number, row in enumerate(rows, start=2):
        values: Row = {}
        for field in table.fields:
            name, raw = str(field["name"]), row[str(field["name"])]
            rules: dict[str, object] = field.get("constraints", {})  # type: ignore[assignment]
            if raw == "":
                if rules.get("required"):
                    problems.append(Problem(file, number, name, "is required"))
                values[name] = None
                continue
            try:
                value = parse(field, raw)
            except ValueError as error:
                problems.append(Problem(file, number, name, str(error)))
                values[name] = None
                continue
            problems += [Problem(file, number, name, message) for message in check_constraints(field, value, raw)]
            if rules.get("unique"):
                if raw in seen_unique.setdefault(name, set()):
                    problems.append(Problem(file, number, name, f"'{raw}' appears twice; it must be unique"))
                seen_unique[name].add(raw)
            values[name] = value
        for rule in ROW_RULES.get(table.name, []):
            message = rule(values)
            if message:
                problems.append(Problem(file, number, "", message))
        typed.append(values)
    key = table.schema.get("primaryKey")
    if key:
        seen: dict[tuple[object, ...], int] = {}
        for number, values in enumerate(typed, start=2):
            identity = tuple(values[k] for k in key)  # type: ignore[union-attr]
            if identity in seen:
                problems.append(Problem(file, number, "", f"same {', '.join(key)} as line {seen[identity]}"))  # type: ignore[arg-type]
            seen.setdefault(identity, number)
    return problems, typed


def git_show(ref: str, path: Path) -> str | None:
    relative = path.resolve().relative_to(ROOT)
    shown = subprocess.run(["git", "show", f"{ref}:{relative}"], cwd=ROOT, capture_output=True, text=True)
    return shown.stdout if shown.returncode == 0 else None


def validate(
    tables: dict[str, Table], base: Callable[[Path], str | None] | None = None
) -> list[Problem]:
    """All problems in the package. `base` returns a table's earlier text, to check it was only appended to."""
    problems: list[Problem] = []
    typed: dict[str, list[Row]] = {}
    for table in tables.values():
        if not table.path.exists():
            problems.append(Problem(f".lab/data/{table.path.name}", 0, "", "is missing"))
            continue
        found, typed[table.name] = validate_table(table)
        problems += found
        if base is not None:
            before = base(table.path)
            now = table.path.read_text(encoding="utf-8")
            if before is not None and not now.startswith(before):
                problems.append(
                    Problem(f".lab/data/{table.path.name}", 0, "", "earlier rows were changed or removed; only append new rows")
                )
    for table in tables.values():
        for foreign in table.schema.get("foreignKeys", []):  # type: ignore[attr-defined]
            target = foreign["reference"]["resource"]
            known = {tuple(r[f] for f in foreign["reference"]["fields"]) for r in typed.get(target, [])}
            for number, row in enumerate(typed.get(table.name, []), start=2):
                identity = tuple(row[f] for f in foreign["fields"])
                if None not in identity and identity not in known:
                    problems.append(
                        Problem(
                            f".lab/data/{table.path.name}", number, ",".join(foreign["fields"]),
                            f"'{','.join(map(str, identity))}' isn't in {target}.csv",
                        )
                    )
    return problems


# ---------- appending ----------

def now_utc() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def append(tables: dict[str, Table], name: str, rows: Iterable[dict[str, str]]) -> list[Problem]:
    """Append rows to a table; if the package is invalid afterwards, undo and return the problems."""
    table = tables[name]
    before = table.path.read_text(encoding="utf-8")
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    for row in rows:
        unknown = set(row) - set(table.field_names)
        if unknown:
            return [Problem(f".lab/data/{table.path.name}", 0, ",".join(sorted(unknown)), "unknown field")]
        filled = dict(row)
        for field in ("recorded_at",):
            if field in table.field_names and not filled.get(field):
                filled[field] = now_utc()
        writer.writerow([filled.get(f, "") for f in table.field_names])
    table.path.write_text(before + ("" if before.endswith("\n") else "\n") + buffer.getvalue(), encoding="utf-8")
    problems = validate(tables)
    if problems:
        table.path.write_text(before, encoding="utf-8")
    return problems


# ---------- reports ----------

def timer_minutes(tables: dict[str, Table], day: int) -> float:
    return round(sum(float(r["minutes"]) for r in typed_rows(tables["sessions"]) if r["day"] == day), 1)  # type: ignore[arg-type]


def answer_sheets(tables: dict[str, Table], day: int) -> list[str]:
    return [str(r["sheet"]) for r in typed_rows(tables["answer_sheets"]) if r["day"] == day]


def latest(rows: list[Row], key: Iterable[str], order: str) -> dict[tuple[object, ...], Row]:
    """The last row for each key, by the `order` field: later rows replace earlier ones."""
    names = list(key)
    result: dict[tuple[object, ...], Row] = {}
    for row in sorted(rows, key=lambda r: r[order]):  # type: ignore[arg-type, return-value]
        result[tuple(row[k] for k in names)] = row
    return result


def due(tables: dict[str, Table], on: date) -> list[dict[str, object]]:
    """Warm-up topics due for review on a date, most overdue first.

    Each topic climbs a ladder of intervals (1, 3, 7, 21, 60 days): correct moves it up,
    missed sends it back to 1 day, unsure or no result keeps it where it is.
    """
    results = {k[0]: r["result"] for k, r in latest(typed_rows(tables["warmup_results"]), ["item_id"], "recorded_at").items()}
    history: dict[str, list[Row]] = {}
    for item in sorted(typed_rows(tables["warmup_items"]), key=lambda r: r["given_at"]):  # type: ignore[arg-type, return-value]
        history.setdefault(str(item["topic_id"]), []).append(item)
    topics = []
    for topic_id, items in history.items():
        level, last = 0, None
        for item in items:
            result = results.get(item["item_id"])
            if result == "correct":
                level = min(level + 1, len(INTERVALS) - 1)
            elif result == "missed":
                level = 0
            last = item
        assert last is not None
        seen = last["given_at"].date()  # type: ignore[union-attr]
        next_review = seen + timedelta(days=INTERVALS[level])
        if next_review <= on:
            topics.append(
                {
                    "topic_id": topic_id,
                    "topic": last["topic"],
                    "source": last["source"],
                    "book": last["book"],
                    "section": last["section"],
                    "last_seen": seen.isoformat(),
                    "last_result": results.get(last["item_id"], "not recorded"),
                    "due": next_review.isoformat(),
                    "days_overdue": (on - next_review).days,
                }
            )
    return sorted(topics, key=lambda t: (-int(t["days_overdue"]), str(t["topic_id"])))  # type: ignore[call-overload]


def pace(tables: dict[str, Table]) -> dict[str, object]:
    """Pace factor per reviewed day (sum of actual / sum of expert) and the average of the last 3."""
    rows = latest(typed_rows(tables["pace"]), ["day", "challenge"], "recorded_at").values()
    days: dict[int, list[float]] = {}
    for row in rows:
        if row["actual_minutes"] is not None:
            totals = days.setdefault(int(row["day"]), [0.0, 0.0])  # type: ignore[call-overload]
            totals[0] += float(row["actual_minutes"])  # type: ignore[arg-type]
            totals[1] += float(row["expert_minutes"])  # type: ignore[arg-type]
    factors = {day: round(actual / expert, 1) for day, (actual, expert) in sorted(days.items()) if expert}
    recent = list(factors.values())[-3:]
    return {"by_day": factors, "plan_with": round(sum(recent) / len(recent), 1) if recent else None}


# ---------- interactive input ----------

def read_line(prompt: str) -> str:
    """input(), but Ctrl+D or the end of piped input stops cleanly, without saving anything."""
    try:
        return input(prompt)
    except (EOFError, KeyboardInterrupt):
        print()
        raise SystemExit("Stopped; nothing was saved.") from None


def ask(prompt: str, field: dict[str, object], default: str = "") -> str:
    """Ask until the answer fits the field's schema; empty is fine unless required."""
    rules: dict[str, object] = field.get("constraints", {})  # type: ignore[assignment]
    hint = f" ({'/'.join(map(str, rules['enum']))})" if "enum" in rules else ""  # type: ignore[call-overload]
    if "minimum" in rules and "maximum" in rules:
        hint = f" ({rules['minimum']}–{rules['maximum']})"
    while True:
        raw = read_line(f"  {prompt}{hint}{f' [{default}]' if default else ''}: ").strip() or default
        if raw == "":
            if rules.get("required"):
                print("    needed; type a value")
                continue
            return ""
        try:
            errors = check_constraints(field, parse(field, raw), raw)
        except ValueError as error:
            errors = [str(error)]
        if not errors:
            return raw
        print(f"    {'; '.join(errors)}")


def collect_feedback(tables: dict[str, Table], day: int) -> list[dict[str, str]]:
    fields = {str(f["name"]): f for f in tables["feedback"].fields}
    print(f"Feedback for day {day:03d}. Rough numbers are fine; press Enter to skip a question.")
    rows: list[dict[str, str]] = []
    while True:
        challenge = read_line("Challenge (A, B, C, or a variant like C-fix; Enter when done): ").strip()
        if not challenge:
            break
        if not re.fullmatch(r"[A-C](-[a-z0-9]+)*", challenge):
            print("  use A, B or C, optionally with a suffix such as C-fix")
            continue
        row = {"day": str(day), "challenge": challenge}
        row["status"] = ask("Status", fields["status"] | {"constraints": {**fields["status"]["constraints"], "required": True}})  # type: ignore[dict-item]
        row["minutes"] = ask("Minutes, roughly", fields["minutes"])
        row["minutes_note"] = ask("Time in your own words (optional)", fields["minutes_note"])
        row["difficulty"] = ask("Difficulty, 1 easy – 5 lost", fields["difficulty"])
        row["clarity"] = ask("Instructions clear? 1 confusing – 5 clear", fields["clarity"])
        row["hints_opened"] = ask("Hints opened", fields["hints_opened"])
        row["stuck"] = ask("Where did you get stuck?", fields["stuck"])
        row["unclear"] = ask("What was wrong or unclear in the instructions?", fields["unclear"])
        rows.append(row)
    print("The day as a whole:")
    day_row = {"day": str(day), "challenge": "day"}
    day_row["energy"] = ask("Energy", fields["energy"])
    day_row["warmup_minutes"] = ask("Minutes on the warm-up", fields["warmup_minutes"])
    day_row["wishes"] = ask("What you'd like more or less of", fields["wishes"])
    if any(v for k, v in day_row.items() if k not in ("day", "challenge")):
        rows.append(day_row)
    return rows


def warmup_results(tables: dict[str, Table], day: int, words: list[str]) -> list[dict[str, str]]:
    """Turn `missed q3 q5 unsure f2 correct rest` into result rows for the day's items."""
    items = [r for r in typed_rows(tables["warmup_items"]) if r["day"] == day]
    if not items:
        raise SystemExit(f"No warm-up items recorded for day {day:03d} yet.")
    by_short = {str(r["item_id"]).split("-", 1)[1]: str(r["item_id"]) for r in items}
    known = latest(typed_rows(tables["warmup_results"]), ["item_id"], "recorded_at")
    chosen: dict[str, str] = {}
    if not words:
        for item in items:
            short = str(item["item_id"]).split("-", 1)[1]
            answer = read_line(f"[{short}] {item['topic']}: {item['prompt']}\n  c correct, m missed, u unsure, Enter skip: ")
            mode = {"c": "correct", "m": "missed", "u": "unsure"}.get(answer.strip().lower()[:1])
            if mode:
                chosen[str(item["item_id"])] = mode
    else:
        mode = None
        for word in words:
            if word in ("correct", "missed", "unsure"):
                mode = word
            elif mode is None:
                raise SystemExit("Start with correct, missed or unsure, for example: missed q3 q5 correct rest")
            elif word == "rest":
                for full in by_short.values():
                    if full not in chosen and (full,) not in known:
                        chosen[full] = mode
            elif word in by_short:
                chosen[by_short[word]] = mode
            else:
                raise SystemExit(f"No item {word} on day {day:03d}; items are {', '.join(sorted(by_short))}")
    return [{"item_id": item_id, "result": result} for item_id, result in chosen.items()]


# ---------- command line ----------

def report_problems(problems: list[Problem]) -> int:
    for problem in problems:
        print(f"✗ {problem}", file=sys.stderr)
    return 1 if problems else 0


def main(argv: list[str], data_dir: Path = DATA) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("validate", help="check every table against its schema")
    check.add_argument("--base", help="git ref to compare with: rows may only be appended")
    add = commands.add_parser("append", help="append one row: TABLE field=value ...")
    add.add_argument("table")
    add.add_argument("values", nargs="+")
    for name in ("feedback", "warmup", "minutes", "answers"):
        sub = commands.add_parser(name)
        sub.add_argument("--day", type=int, required=True)
        if name == "warmup":
            sub.add_argument("words", nargs="*", help="missed q3 q5 unsure f2 correct rest")
    due_cmd = commands.add_parser("due", help="warm-up topics due for review")
    due_cmd.add_argument("--on", type=date.fromisoformat, default=date.today())
    due_cmd.add_argument("--json", action="store_true")
    commands.add_parser("pace", help="pace factor per day and the planning average")
    args = parser.parse_args(argv)
    tables = load_package(data_dir)

    if args.command == "validate":
        base = (lambda path: git_show(args.base, path)) if args.base else None
        problems = validate(tables, base)
        if not problems:
            print(f"✓ {len(tables)} tables valid" + (f", only appended since {args.base}" if args.base else ""))
        return report_problems(problems)
    if args.command == "append":
        pairs = [v.split("=", 1) for v in args.values]
        if any(len(p) != 2 for p in pairs):
            parser.error("values are field=value")
        return report_problems(append(tables, args.table, [dict(pairs)]))  # type: ignore[arg-type]
    if args.command == "feedback":
        rows = collect_feedback(tables, args.day)
        problems = append(tables, "feedback", rows) if rows else []
        if not problems:
            print(f"Saved {len(rows)} feedback rows.")
        return report_problems(problems)
    if args.command == "warmup":
        rows = [r | {"recorded_at": now_utc()} for r in warmup_results(tables, args.day, args.words)]
        problems = append(tables, "warmup_results", rows) if rows else []
        if not problems:
            print(f"Saved {len(rows)} warm-up results.")
        return report_problems(problems)
    if args.command == "minutes":
        print(f"{timer_minutes(tables, args.day):g}")
        return 0
    if args.command == "answers":
        print("\n".join(answer_sheets(tables, args.day)))
        return 0
    if args.command == "due":
        topics = due(tables, args.on)
        if args.json:
            print(json.dumps(topics, indent=2, ensure_ascii=False))
        else:
            for t in topics:
                print(f"{t['topic_id']}: {t['topic']} (last {t['last_seen']}, {t['last_result']}, due {t['due']})")
        return 0
    print(json.dumps(pace(tables), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
