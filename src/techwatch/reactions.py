"""Record a reaction to a digest item: +1 (more like this), -1 (less), 0 (forget my vote).

The file only grows: each vote is a line, and the last one on a URL is the one that counts.
`/profil` reads it to propose changes to profil.md.
"""

import argparse
import json
import sys
from datetime import date
from pathlib import Path


def record(file: Path, url: str, vote: int, title: str = "", note: str = "", day: str | None = None) -> None:
    entry = {"date": day or date.today().isoformat(), "url": url, "title": title, "vote": vote}
    if note:
        entry["note"] = note
    # A hand edit may drop the final newline: without one, this vote would fuse with the last.
    text = file.read_text(encoding="utf-8") if file.exists() else ""
    start = "\n" if text and not text.endswith("\n") else ""
    with file.open("a", encoding="utf-8") as out:
        out.write(start + json.dumps(entry, ensure_ascii=False) + "\n")


def _last_entries(file: Path) -> dict[str, dict]:
    """The vote that counts for each URL, oldest first."""
    if not file.exists():
        return {}
    last = {}
    for number, line in enumerate(file.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            entry = json.loads(line)
            url, _ = entry["url"], entry["vote"]
            last.pop(url, None)  # a new vote moves the URL to the end
            last[url] = entry
        except (ValueError, KeyError, TypeError):
            print(f"{file}:{number}: not a vote, skipped", file=sys.stderr)
    return last


def votes(file: Path) -> dict[str, int]:
    """The vote that counts for each URL; URLs whose last vote is 0 are left out."""
    return {url: entry["vote"] for url, entry in _last_entries(file).items() if entry["vote"]}


def voted_titles(file: Path, limit: int = 30) -> dict[str, list[str]]:
    """The latest liked and disliked items, newest first, for /veille to rank by."""
    titles: dict[str, list[str]] = {"liked": [], "disliked": []}
    for url, entry in reversed(_last_entries(file).items()):
        side = {1: "liked", -1: "disliked"}.get(entry["vote"])
        if side and len(titles[side]) < limit:
            text = entry.get("title") or url
            titles[side].append(f"{text} — {entry['note']}" if entry.get("note") else text)
    return titles


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("vote", type=int, choices=[1, -1, 0])
    parser.add_argument("url")
    parser.add_argument("--title", default="")
    parser.add_argument("--note", default="")
    # The repository's file, wherever the command runs from (the project is installed editable).
    parser.add_argument("--file", type=Path, default=Path(__file__).resolve().parents[2] / "reactions.jsonl")
    args = parser.parse_args()
    record(args.file, args.url, args.vote, title=args.title, note=args.note)
    return 0


if __name__ == "__main__":
    sys.exit(main())
