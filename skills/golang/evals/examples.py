"""Compile selected Markdown examples in an isolated copy of the fixture module."""

import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def snippet(name: str, declaration: str) -> str:
    text = (ROOT.parent / "references" / f"{name}.md").read_text()
    (code,) = [
        block
        for block in re.findall(r"^```go\n(.*?)^```", text, re.MULTILINE | re.DOTALL)
        if declaration in block
    ]
    return code


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "examples"
        shutil.copytree(ROOT / "fixtures", root)
        env = dict(os.environ, GOWORK="off")

        def go(*args: str) -> str:
            return subprocess.check_output(
                ["go", *args], cwd=root, env=env, text=True
            ).strip()

        version = go("env", "GOVERSION")
        minor = int(version.split(".")[1])
        print("Example toolchain", version, flush=True)
        if minor in (25, 26):
            env["GOEXPERIMENT"] = "jsonv2"
        if minor >= 23:
            go("mod", "edit", f"-go=1.{minor}.0")
        sections = {
            "base": [
                ("concurrency/conc", "func batch("),
                ("concurrency/coordination", "func drain("),
                ("style/modern-go", "func NewCache["),
                ("concurrency/guide", "func sendComputed("),
                ("testing/testdeep", "func TestContract("),
                ("testing/testdeep", "func TestHealth("),
                ("logging/guide", "type ctxHandler"),
                ("logging/guide", "type RequestMeta"),
                ("errors/guide", "func writeAndClose("),
                ("http/guide", "func runServer("),
            ]
        }
        if minor >= 23:
            sections["iter"] = [("style/modern-go", "func Take[")]
        if minor >= 25:
            sections["modern"] = [
                ("json/guide", "type Envelope"),
                ("json/jsontext", "func consume("),
                ("testing/integration", "func TestDeadline("),
            ]
        for name, sources in sections.items():
            code = (root / f"{name}.txt").read_text()
            for guide, function in sources:
                body = snippet(guide, function)
                if function == "func runServer(":
                    body = body[body.index(function) :]
                code += "\n" + body
            (root / f"{name}_test.go").write_text(code)
        subprocess.run(
            [
                "go",
                "test",
                "-mod=readonly",
                "-race",
                "-count=1",
                "-timeout=60s",
                "-v",
                "./...",
            ],
            cwd=root,
            env=env,
            check=True,
        )


if __name__ == "__main__":
    main()
