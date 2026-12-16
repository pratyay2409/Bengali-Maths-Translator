"""Validate reviewed translation batches and screen for cross-split overlap."""

import argparse
from collections import Counter
import csv
from difflib import SequenceMatcher
from itertools import combinations
from pathlib import Path
import re
import sys
import unicodedata


FIELDS = (
    "id", "source_id", "split", "topic", "english", "bengali",
    "review_status", "permission_basis",
)
SPLITS = ("train", "dev", "test")
MATH = re.compile(r"\$([^$\n]+)\$")
NUMBER = re.compile(r"[0-9]+(?:\.[0-9]+)?")
MATH_TOKEN = re.compile(r"[0-9]+(?:\.[0-9]+)?|[a-zA-Z]|[^\s]")
WORD = re.compile(r"[a-z]+|[0-9]+(?:\.[0-9]+)?")


def read_batches(paths):
    rows = []
    identifiers = set()
    prompts = {}
    source_splits = {}
    for path in paths:
        with path.open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream, strict=True)
            if tuple(reader.fieldnames or ()) != FIELDS:
                raise ValueError(f"{path}: expected columns {', '.join(FIELDS)}")
            for row in reader:
                location = f"{path}:{reader.line_num}"
                if None in row or any(not value or not value.strip() for value in row.values()):
                    raise ValueError(f"{location}: missing or extra field")
                identifier = row["id"]
                split = row["split"]
                if identifier in identifiers:
                    raise ValueError(f"{location}: duplicate ID {identifier}")
                if row["review_status"] != "approved" or split not in SPLITS:
                    raise ValueError(f"{location}: {identifier} needs an approval and a valid split")
                if source_splits.setdefault(row["source_id"], split) != split:
                    raise ValueError(f"{location}: source {row['source_id']} crosses splits")

                english, bengali = row["english"], row["bengali"]
                prompt = " ".join(unicodedata.normalize("NFKC", english).casefold().split())
                if prompt in prompts:
                    raise ValueError(f"{location}: {identifier} duplicates English prompt {prompts[prompt]}")
                for text in (english, bengali):
                    if "$" in MATH.sub("", text):
                        raise ValueError(f"{location}: {identifier} has an unmatched math delimiter")
                if Counter(MATH.findall(english)) != Counter(MATH.findall(bengali)):
                    raise ValueError(f"{location}: {identifier} changes a marked math span")
                if Counter(NUMBER.findall(english)) != Counter(NUMBER.findall(bengali)):
                    raise ValueError(f"{location}: {identifier} changes an ASCII numeral")
                if any(char.isdecimal() and not char.isascii() for char in bengali):
                    raise ValueError(f"{location}: {identifier} uses non-ASCII digits in Bengali")
                identifiers.add(identifier)
                prompts[prompt] = identifier
                rows.append(row)

    missing = set(SPLITS) - {row["split"] for row in rows}
    if missing:
        raise ValueError(f"Missing approved rows for: {', '.join(sorted(missing))}")
    return rows


def math_template(text):
    """Mask constants and variable names while preserving operators and superscripts."""
    variables = {}
    spans = []
    for span in MATH.findall(text):
        tokens = []
        for token in MATH_TOKEN.findall(span.replace("−", "-")):
            if NUMBER.fullmatch(token):
                tokens.append("#")
            elif token.isascii() and token.isalpha():
                tokens.append(variables.setdefault(token, f"v{len(variables)}"))
            else:
                tokens.append(token)
        spans.append(tuple(tokens))
    return tuple(spans)


def prose_template(text):
    words = WORD.findall(MATH.sub(" formula ", text.casefold()))
    return tuple("#" if NUMBER.fullmatch(word) else word for word in words)


def screen_overlaps(rows):
    profiles = [(row, math_template(row["english"]), prose_template(row["english"])) for row in rows]
    for (left, left_math, left_prose), (right, right_math, right_prose) in combinations(profiles, 2):
        if left["split"] == right["split"]:
            continue
        reasons = []
        if left_math == right_math and any(len(span) >= 5 for span in left_math):
            reasons.append("same marked formula pattern after masking constants and variable names")
        if min(len(left_prose), len(right_prose)) >= 6:
            similarity = SequenceMatcher(None, left_prose, right_prose, autojunk=False).ratio()
            if similarity >= 0.80:
                reasons.append(f"similar English wording ({similarity:.0%})")
        if reasons:
            yield left, right, reasons


def overlap_key(left, right):
    return tuple(sorted((row["id"], row["english"]) for row in (left, right)))


def read_overlap_reviews(path):
    if path is None:
        return {}
    columns = ("left_id", "right_id", "left_english", "right_english", "reason")
    reviews = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        if tuple(reader.fieldnames or ()) != columns:
            raise ValueError(f"{path}: expected columns {', '.join(columns)}")
        for row in reader:
            if None in row or any(not value or not value.strip() for value in row.values()):
                raise ValueError(f"{path}:{reader.line_num}: incomplete overlap review")
            key = tuple(sorted((
                (row["left_id"], row["left_english"]),
                (row["right_id"], row["right_english"]),
            )))
            if key in reviews:
                raise ValueError(f"{path}:{reader.line_num}: duplicate overlap review")
            reviews[key] = row["reason"]
    return reviews


def write_splits(rows, directory):
    # A fresh directory keeps older splits intact and prevents overwriting source CSVs.
    directory.mkdir(parents=True, exist_ok=False)
    for split in SPLITS:
        with (directory / f"{split}.csv").open("x", encoding="utf-8-sig", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(row for row in rows if row["split"] == split)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("batches", nargs="+", type=Path, help="Reviewed CSV files using the project schema.")
    parser.add_argument("--reviewed-overlaps", type=Path, help="CSV of documented overlap decisions.")
    parser.add_argument("--output-dir", type=Path, help="New directory for the validated split CSVs.")
    args = parser.parse_args()
    try:
        rows = read_batches(args.batches)
        counts = Counter(row["split"] for row in rows)
        print("Validated counts:", ", ".join(f"{split}={counts[split]}" for split in SPLITS))
        reviews = read_overlap_reviews(args.reviewed_overlaps)
        pending = 0
        for left, right, reasons in screen_overlaps(rows):
            description = f"{left['id']} ({left['split']}) and {right['id']} ({right['split']})"
            decision = reviews.get(overlap_key(left, right))
            if decision:
                print(f"Reviewed {description}: {', '.join(reasons)}. {decision}")
            else:
                print(f"Review needed for {description}: {', '.join(reasons)}")
                pending += 1
        if pending:
            print(f"{pending} cross-split candidate(s) need review before exporting splits.")
            return 2
        print("No unresolved cross-split overlap candidates.")
        if args.output_dir:
            write_splits(rows, args.output_dir)
            print(f"Split CSVs written to {args.output_dir}")
    except (OSError, ValueError, csv.Error) as error:
        print(f"Validation failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
