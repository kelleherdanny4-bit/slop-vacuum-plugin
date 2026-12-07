#!/usr/bin/env python3
"""Assemble a standalone Slop Vacuum results file from a draft and marks."""
import argparse
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="UTF-8 source draft")
    parser.add_argument("marks", type=Path, help="Results JSON")
    parser.add_argument("output", type=Path, help="New HTML file")
    args = parser.parse_args()

    try:
        source = args.source.read_bytes().decode("utf-8-sig")
        results = json.loads(args.marks.read_text(encoding="utf-8-sig"))
        if not isinstance(results, dict) or not isinstance(results.get("marks"), list):
            raise ValueError("Results JSON must contain a marks array.")
        for mark in results["marks"]:
            if (not isinstance(mark, dict)
                or not isinstance(mark.get("original"), str)
                or not mark["original"]
                or not isinstance(mark.get("suggestion"), str)):
                raise ValueError("Every mark needs original text and a replacement string.")
        template = Path(__file__).with_name("results-view.html").read_text(encoding="utf-8")
        # Keep draft text inside the data element even when it contains literal HTML.
        data = json.dumps({"source": source, "results": results}).replace("<", "\\u003c")
        with args.output.open("x", encoding="utf-8") as output:
            output.write(template.replace("__RESULTS_PAYLOAD__", data, 1))
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")

    print(args.output.resolve())


if __name__ == "__main__":
    main()
