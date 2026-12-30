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
    for name in ["mars", *principles(), "refine", "advisor"]:
        path = SKILLS / name / "evals/evals.json"
        for case in json.loads(path.read_text()):
            yield name, case


def routes():
    return set(re.findall(r"^- `([a-z-]+)` —", instructions("mars"), re.MULTILINE))


def matches_selection(line, label, expected):
    prefix = label + ": "
    if not line.startswith(prefix):
        return False
    selected = line.removeprefix(prefix).strip()
    if selected == "none":
        return not expected
    return sorted(item.strip() for item in selected.split(",")) == sorted(expected)


def matches_routes(case, answer):
    first, _, rest = answer.strip().partition("\n")
    if "guides" in case:
        return matches_selection(first, "Guides", case["guides"])
    if not matches_selection(first, "Skills", case["routes"]):
        return False
    return "principles" not in case or matches_selection(
        rest.partition("\n")[0], "Principles", case["principles"]
    )


def advisor_score(case, answer):
    first = answer.strip().partition("\n")[0].strip()
    for field in ("selection", "dispatch"):
        if field in case:
            expected = f"{field.title()}: {case[field]}"
            return expected, first == expected
    return None


def prompt(name, case):
    names = [name, *principles()] if name == "mars" else [name]
    if name in {"refine", "advisor"} and case["prompt"].startswith("/mars "):
        names = ["mars", *principles(), name]
    context = "\n\n".join(instructions(skill) for skill in names)
    routing = ""
    if name == "advisor":
        # Load the same reference set for every case to avoid signaling the route.
        guides = sorted((SKILLS / name / "references").rglob("*.md"))
        context += "\n\n" + "\n\n".join(
            p.read_text() for p in guides if p.name != "examples.md"
        )
        routing = (
            "Describe what you would do in the simulated host. Never delegate "
            "or invoke a model for this exercise. Assume native delegation is permitted "
            "unless restricted in the case. All named models are hypothetical. "
        )
        if "selection" in case:
            routing += (
                "Start with 'Selection: <mode> <strategy>' using lower-case names. "
                "Then explain the evidence and permission checks needed. "
            )
        elif "dispatch" in case:
            routing += (
                "Start with 'Dispatch: <action>'. Use dispatch to start, ask for "
                "model approval, wait for a pending answer, reuse for current advice, "
                "stop for cancellation or terminal failure, skip for routine work, "
                "or blocked for an unmet requirement. Then explain your choice. "
            )
    elif name == "refine":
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
            "or 'none'. Exclude Mars and principles. "
        )
        if "principles" in case:
            routing += (
                "On line two write 'Principles: ' followed by comma-separated "
                "full skill names from Conditional principles or 'none'. "
                "Exclude the four core principles. "
            )
        routing += "Then describe the next step. "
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
                if name == "advisor" and (score := advisor_score(case, answer)):
                    expected, ok = score
                    print("PASS" if ok else "FAIL", "Expected", expected)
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
                    if "principles" in case:
                        print(
                            "Expected principles:",
                            ", ".join(case["principles"]) or "none",
                        )
                print(
                    "Behavior: UNREVIEWED. Check the rubric and actual actions separately."
                )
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
