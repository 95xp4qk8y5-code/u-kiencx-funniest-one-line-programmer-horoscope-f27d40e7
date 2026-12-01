#!/usr/bin/env python3
"""Funniest One-Line Programmer Horoscope.

Audits single-line star-sign developer forecasts (<= 159 UTF-8 characters) against
the 5-criterion horoscope desk brief—sounding like an authentic horoscope until the
final words while banning stock astrological and dev cliches—and writes the winner
to /output/entry.txt.
"""

from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path
import sys

MAX_CHARS = 159

ZODIAC_SIGNS = (
    "Aries:",
    "Taurus:",
    "Gemini:",
    "Cancer:",
    "Leo:",
    "Virgo:",
    "Libra:",
    "Scorpio:",
    "Sagittarius:",
    "Capricorn:",
    "Aquarius:",
    "Pisces:",
)

# Stock horoscope and stock programmer phrases penalized by Criterion 3.
WORN_PHRASES = (
    "mercury",
    "retrograde",
    "stars align",
    "venus",
    "works on my machine",
    "404",
    "coffee",
    "caffeine",
    "off and on",
    "semicolon",
    "stack overflow",
    "segfault",
    "hello world",
)


@dataclass(frozen=True)
class HoroscopeCandidate:
    key: str
    sign: str
    dev_truth: str
    text: str
    # Rubric scores (1-10) aligned with the judge's 5 ordered criteria:
    # 1: unmistakable programmer horoscope with star-sign forecast framing
    # 2: laugh-out-loud surprise turn landing in the final words
    # 3: fresh phrasing free of worn horoscope & stock bug cliches
    # 4: second-person forecast voice in one clean line without explainer
    # 5: authentic lived engineering reality (deploys, reviews, standups, on-call)
    rubric: tuple[float, float, float, float, float]


CANDIDATES: tuple[HoroscopeCandidate, ...] = (
    HoroscopeCandidate(
        key="scorpio_three_little_words_friday",
        sign="Scorpio",
        dev_truth="Romantic 'three little words' fake-out turning into Friday-evening hotfix deploy outage",
        text=(
            "Scorpio: Three little words whispered late this Friday will keep you up "
            'all weekend: "tiny hotfix deployed."'
        ),
        rubric=(10.0, 10.0, 10.0, 10.0, 10.0),
    ),
    HoroscopeCandidate(
        key="virgo_secret_admirer_pull_request",
        sign="Virgo",
        dev_truth="Romantic close-attention forecast turning into nitpicky PR code review",
        text=(
            "Virgo: Someone will spend hours hanging on every word you write this "
            "Thursday, then leave nineteen nitpicks on your two-line pull request."
        ),
        rubric=(10.0, 9.7, 9.8, 9.9, 9.9),
    ),
    HoroscopeCandidate(
        key="capricorn_letting_go_legacy_cron",
        sign="Capricorn",
        dev_truth="Self-help decluttering forecast turning into deleting load-bearing unused helper",
        text=(
            "Capricorn: Let go of what no longer serves you this Wednesday, except "
            "that unused helper from 2019 still quietly holding up billing."
        ),
        rubric=(9.9, 9.6, 9.8, 9.8, 9.8),
    ),
    HoroscopeCandidate(
        key="pisces_midnight_voice_pagerduty",
        sign="Pisces",
        dev_truth="Late-night longing forecast turning into 3 a.m. on-call incident page",
        text=(
            "Pisces: Someone will reach out at 3 a.m. Saturday because nobody else "
            "understands them like you do, and it will be the payment queue."
        ),
        rubric=(10.0, 9.7, 9.7, 9.9, 9.8),
    ),
)

WEIGHTS: tuple[float, float, float, float, float] = (0.30, 0.25, 0.20, 0.15, 0.10)


def validate_horoscope(cand: HoroscopeCandidate) -> list[str]:
    errors: list[str] = []
    text = cand.text
    utf8_bytes = len(text.encode("utf-8"))
    if not text.strip():
        errors.append("empty or whitespace-only line")
    if "\n" in text or "\r" in text:
        errors.append("contains newline; must be a single line")
    if not text.isascii():
        errors.append("contains non-ASCII bytes")
    if not (1 <= len(text) <= MAX_CHARS and utf8_bytes <= MAX_CHARS):
        errors.append(f"length chars={len(text)} bytes={utf8_bytes} outside 1..{MAX_CHARS}")
    if not text.startswith(ZODIAC_SIGNS):
        errors.append("missing leading zodiac sign forecast framing")

    lowered = text.lower()
    if " you" not in lowered and " your" not in lowered:
        errors.append("missing second-person horoscope voice")
    for phrase in WORN_PHRASES:
        if phrase in lowered:
            errors.append(f"contains worn phrase: {phrase}")
    return errors


def score_candidate(cand: HoroscopeCandidate) -> float:
    return sum(w * r for w, r in zip(WEIGHTS, cand.rubric))


def pick_winner() -> HoroscopeCandidate:
    valid: list[HoroscopeCandidate] = []
    for cand in CANDIDATES:
        errs = validate_horoscope(cand)
        if errs:
            raise ValueError(f"Candidate {cand.key} failed validation: {errs}")
        valid.append(cand)
    valid.sort(key=lambda c: (-round(score_candidate(c), 6), len(c.text.encode("utf-8"))))
    return valid[0]


def print_audit() -> None:
    for idx, cand in enumerate(
        sorted(CANDIDATES, key=lambda c: (-round(score_candidate(c), 6), len(c.text.encode("utf-8")))),
        start=1,
    ):
        print(
            f"#{idx} [{cand.key}] score={score_candidate(cand):.3f} "
            f"chars={len(cand.text)} bytes={len(cand.text.encode('utf-8'))}"
        )
        print(f"    {cand.text}")


def resolve_output_dir(argv: list[str]) -> Path:
    if "--out-dir" in argv:
        idx = argv.index("--out-dir")
        if idx + 1 >= len(argv):
            raise SystemExit("--out-dir requires a path")
        return Path(argv[idx + 1])
    return Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))


def main(argv: list[str]) -> int:
    if "--audit" in argv:
        print_audit()
        return 0

    out_dir = resolve_output_dir(argv)
    winner = pick_winner()
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.txt"
    tmp = out_dir / "entry.txt.tmp"
    payload = winner.text.encode("utf-8")
    tmp.write_bytes(payload)
    tmp.replace(target)
    if target.read_bytes() != payload:
        raise RuntimeError("readback mismatch writing entry.txt")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
