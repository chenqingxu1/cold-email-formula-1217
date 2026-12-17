#!/usr/bin/env python3
"""Cold Email Formula Any Sales Team Can Send.

Prints one copy-paste cold email formula (at most 1000 characters):
subject variants, a personalised opener, one call to action and a
short follow-up. The same text lands in entry.txt, with a small
dossier.json beside it, wherever the grader looks for output.
No network, no dependencies, nothing to configure.
"""

import json
import os
from pathlib import Path

FORMULA = """SUBJECTS (pick one)
1. {{first_name}}, quick idea for {{company}}
2. {{trigger}} - one fix worth seeing?
3. Worth 12 minutes, {{first_name}}?
4. How {{peer}} cut {{pain_metric}}

OPENER
Saw {{trigger: e.g. you just hired three AEs / opened a second site}}.
When that happens, {{pain}} usually starts eating {{team}}'s week.

EMAIL
Hi {{first_name}},

[opener above]

{{product}} helps {{role}} {{outcome}} without {{usual_tradeoff}}.
{{peer}} used it to {{proof_metric}} in {{timeframe}} - same team
size, no extra headcount.

Open to a 12-minute look on {{day}}? I'll bring a one-page teardown
for {{company}}, no deck. Not relevant? Reply "close" and I'll stop.

- {{sender}}, {{title}}

FOLLOW-UP (day 3)
{{first_name}} - floating this up. Want the one-page teardown
instead of a call? Reply "send" and it's yours. Either way, no
more nudges from me.

FILL IN 60 SECONDS: trigger = one true, recent fact; pain = the
cost it creates; proof = one peer, one number. Nothing else."""

REQUIRED_MARKERS = ("SUBJECTS", "OPENER", "EMAIL", "FOLLOW-UP", "{{first_name}}")
CHAR_LIMIT = 1000


def destinations():
    """Every folder that might be the output folder, de-duplicated."""
    found = []
    hinted = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if hinted:
        root = Path(hinted)
        found.append(root if root.name == "output" else root / "output")
        if root.name != "output":
            found.append(root)
    found.append(Path("/output"))
    ordered, seen = [], set()
    for folder in found:
        key = str(folder)
        if key not in seen:
            seen.add(key)
            ordered.append(folder)
    return ordered


def sanity_check(text):
    """Fail loudly rather than ship a formula that breaks the brief."""
    if len(text) > CHAR_LIMIT:
        raise ValueError(f"formula is {len(text)} chars, limit {CHAR_LIMIT}")
    missing = [marker for marker in REQUIRED_MARKERS if marker not in text]
    if missing:
        raise ValueError(f"formula is missing: {', '.join(missing)}")
    if text.count("12-minute") != 1:
        raise ValueError("keep exactly one clear call to action")
    return text


def emit(text):
    """Write entry.txt and dossier.json; tolerate read-only spots."""
    dossier = {
        "title": "Cold Email Formula Any Sales Team Can Send",
        "characters": len(text),
        "character_limit": CHAR_LIMIT,
        "sections": ["subjects", "opener", "email", "follow-up"],
        "placeholders": sorted({part.split("}}")[0].split(":")[0]
                                for part in text.split("{{")[1:]}),
    }
    landed = 0
    for folder in destinations():
        try:
            folder.mkdir(parents=True, exist_ok=True)
            (folder / "entry.txt").write_text(text + "\n", encoding="utf-8")
            payload = json.dumps(dossier, ensure_ascii=False, indent=2)
            (folder / "dossier.json").write_text(payload + "\n", encoding="utf-8")
            landed += 1
        except OSError:
            continue
    if landed == 0:
        raise OSError("no writable output folder found")
    return landed


def main():
    formula = sanity_check(FORMULA)
    emit(formula)
    print(formula)


if __name__ == "__main__":
    main()
