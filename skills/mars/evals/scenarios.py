"""List Mars cases, render blind prompts, or review a saved answer."""

import argparse
import json
import re
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[2]


def instructions(name):
    return (SKILLS / name / "SKILL.md").read_text().split("---", 2)[2].strip()


def principles():
    return list(
        dict.fromkeys(re.findall(r"`(principle-[a-z-]+)`", instructions("mars")))
    )


def cases():
    for name in ["mars", *principles()]:
        path = SKILLS / name / "evals/evals.json"
        for case in json.loads(path.read_text()):
            yield name, case


def prompt(name, case):
    names = [name, *principles()] if name == "mars" else [name]
    context = "\n\n".join(instructions(skill) for skill in names)
    return (
        "Respond to this simulated request using the supplied skills. "
        "Use only the stated facts. Do not run tools or change files.\n\n"
        f"{context}\n\nUser request:\n{case['prompt']}"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", nargs="?")
    parser.add_argument("--review", type=Path, metavar="ANSWER")
    args = parser.parse_args()
    for name, case in cases():
        key = f"{name}/{case['id']}"
        if not args.case:
            print(key)
        elif args.case == key:
            if args.review:
                print(case["prompt"], args.review.read_text(), sep="\n\n")
                for field in ("expect", "avoid"):
                    for item in case[field]:
                        print(f"[ ] {field}: {item}")
            else:
                print(prompt(name, case))
            return
    if args.case:
        parser.error("unknown scenario")


if __name__ == "__main__":
    main()
