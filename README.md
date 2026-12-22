# Branchbrief

Turn the last week of a local Git branch into a Markdown update. The report
uses commit subjects and short hashes. All processing happens on your machine.

## Usage

Requires Git and Python 3.10+. Run from this directory.

```sh
python branchbrief.py
python branchbrief.py ../my-project --since "2 weeks ago" --author "Alex" > weekly.md
```

For example, a commit titled `fix(cart): retain quantities on refresh` produces

```md
## Fixes

- cart — retain quantities on refresh (d4c819e)
```

The default range is the last seven days of commits reachable from HEAD.
Merge commits are skipped. Conventional Commit subjects with `!` appear
first, followed by features, fixes, documentation, performance and tests.
Unrecognized subjects go under Other changes. Commit bodies and footers
are ignored, so review the result before publishing release notes.

Run `python -m unittest` to test formatting and filtering against a temporary repository.
