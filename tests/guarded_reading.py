"""Replay three-digit reading decisions on paired outputs from reading_comparison.py.

Run: python tests/guarded_reading.py boundary.jsonl

Each row must pair HierGen and full-context answers to the same three-ASCII-digit
task. Use the full-context answer only when HierGen's answer, stripped of
surrounding whitespace, violates that format. A wrong three-digit answer still
passes the guard. This offline comparison measures accuracy and the fraction
of requests that would retry. Both answers have already been generated.
"""
import argparse
import json
from pathlib import Path
import re


CODE = re.compile(r"[0-9]{3}")


def evaluate(lines):
    cases = fallbacks = valid_but_wrong = 0
    hiergen_correct = baseline_correct = routed_correct = 0
    for number, line in enumerate(lines, 1):
        try:
            row = json.loads(line)
        except ValueError as error:
            raise ValueError(f"line {number}: invalid JSON") from error
        if not isinstance(row, dict) or not all(
            isinstance(row.get(key), str) for key in ("expected", "baseline", "hiergen")
        ):
            raise ValueError(f"line {number}: expected, baseline and hiergen must be strings")
        expected = row["expected"]
        if not CODE.fullmatch(expected):
            raise ValueError(f"line {number}: expected must be three ASCII digits")

        hiergen = row["hiergen"].strip()
        baseline = row["baseline"].strip()
        accepted = CODE.fullmatch(hiergen) is not None
        answer = hiergen if accepted else baseline

        cases += 1
        fallbacks += not accepted
        valid_but_wrong += accepted and hiergen != expected
        hiergen_correct += hiergen == expected
        baseline_correct += baseline == expected
        routed_correct += answer == expected

    if not cases:
        raise ValueError("input contains no cases")
    return {
        "cases": cases,
        "fallbacks": fallbacks,
        "fallback_rate": fallbacks / cases,
        "hiergen_correct": hiergen_correct,
        "baseline_correct": baseline_correct,
        "routed_correct": routed_correct,
        "accepted_but_wrong": valid_but_wrong,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("comparisons", type=Path, help="Paired JSONL from reading_comparison.py")
    args = parser.parse_args()
    try:
        with args.comparisons.open(encoding="utf-8") as lines:
            summary = evaluate(lines)
    except (OSError, ValueError) as error:
        parser.exit(2, f"{parser.prog}: {error}\n")
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
