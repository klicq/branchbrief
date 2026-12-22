"""Read a local Git log and summarize non-merge commits in Markdown."""

import argparse
import re
import subprocess
from collections import defaultdict


TITLES = {"feat": "Features", "fix": "Fixes", "docs": "Documentation",
          "perf": "Performance", "test": "Tests"}
PREFIX = re.compile(r"^([a-z]+)(?:\(([^)]+)\))?(!)?:\s+(.+)$")


def summarize(log):
    groups = defaultdict(list)
    for entry in log.splitlines():
        sha, subject = entry.split("\t", 1)
        match = PREFIX.match(subject)
        title = "Other changes"
        if match:
            kind, scope, breaking, text = match.groups()
            title = "Breaking changes" if breaking else TITLES.get(kind, title)
            if title != "Other changes":
                subject = f"{scope} — {text}" if scope else text
        subject = re.sub(r"([\\\x60*_\[\]<>~])", r"\\\1", subject)
        groups[title].append(f"- {subject} ({sha})")

    sections = []
    for title in ("Breaking changes", *TITLES.values(), "Other changes"):
        if title in groups:
            sections.append("\n".join([f"## {title}", "", *groups[title]]))
    return "\n\n".join(sections) or "No matching commits."


def history(repo, since, author):
    command = ["git", "-C", repo, "log", "--no-merges", "--no-show-signature",
               "--format=%h%x09%s", "--encoding=UTF-8", f"--since={since}"]
    if author:
        command.append(f"--author={author}")
    result = subprocess.run(command + ["HEAD", "--"], text=True, encoding="utf-8",
                            errors="replace", capture_output=True, check=False)
    if result.returncode:
        raise ValueError(result.stderr.strip() or "Cannot read Git history")
    return result.stdout


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", nargs="?", default=".", help="local Git working tree")
    parser.add_argument("--since", default="7 days ago", help="Git date expression")
    parser.add_argument("--author", help="Git author regular expression")
    args = parser.parse_args()
    try:
        print(summarize(history(args.repo, args.since, args.author)))
    except (ValueError, OSError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
