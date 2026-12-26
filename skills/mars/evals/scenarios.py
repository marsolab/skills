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
    for name in ["mars", *principles(), "refine"]:
        path = SKILLS / name / "evals/evals.json"
        for case in json.loads(path.read_text()):
            yield name, case


def routes():
    return set(re.findall(r"^- `([a-z-]+)` —", instructions("mars"), re.MULTILINE))


def matches_routes(case, answer):
    field, prefix = (
        ("guides", "Guides: ") if "guides" in case else ("routes", "Skills: ")
    )
    first = answer.strip().partition("\n")[0]
    if not first.startswith(prefix):
        return False
    selected = first.removeprefix(prefix).strip()
    if selected == "none":
        return not case[field]
    return sorted(item.strip() for item in selected.split(",")) == sorted(case[field])


def prompt(name, case):
    names = [name, *principles()] if name == "mars" else [name]
    if name == "refine" and case["prompt"].startswith("/mars "):
        names = ["mars", *principles(), "refine"]
    context = "\n\n".join(instructions(skill) for skill in names)
    routing = ""
    if name == "refine":
        routing = (
            "Assume installed skills are available. Respond to this turn only. "
            "Simulate any form by writing its question and options, then stop. "
            "Assume a form is available unless stated otherwise. "
        )
    elif "guides" in case:
        routing = (
            "Choose the relevant Prove It's Done guides. Start with 'Guides: ' followed by "
            "comma-separated filenames without directories or extensions. "
            "Then explain how to handle the request. "
        )
    elif "routes" in case:
        routing = (
            "For this routing exercise assume all skills are installed. "
            "Start with 'Skills: ' followed by comma-separated task skill names "
            "or 'none'. Exclude Mars and principles. Then describe the next step. "
        )
    return (
        "Respond to this simulated request using the supplied skills. "
        f"{routing}"
        "Use only the stated facts. Do not run tools or change files.\n\n"
        f"{context}\n\nUser request:\n{case['prompt']}"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", nargs="?")
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--review", type=Path, metavar="ANSWER")
    action.add_argument(
        "--reply", action="store_true", help="print the scripted user reply"
    )
    args = parser.parse_args()
    if not args.case and (args.reply or args.review):
        parser.error("specify a scenario")
    for name, case in cases():
        key = f"{name}/{case['id']}"
        if not args.case:
            print(key)
        elif args.case == key:
            if args.reply:
                if "reply" not in case:
                    parser.error("this scenario has no scripted reply")
                print(case["reply"])
            elif args.review:
                answer = args.review.read_text()
                print(case["prompt"], answer, sep="\n\n")
                if "mode" in case:
                    print("Expected handling:", case["mode"])
                    if "reply" in case:
                        print("Scripted user reply:", case["reply"])
                if "routes" in case or "guides" in case:
                    field = "guides" if "guides" in case else "routes"
                    print(
                        "Routing:", "PASS" if matches_routes(case, answer) else "FAIL"
                    )
                    print(f"Expected {field}:", ", ".join(case[field]) or "none")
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
