"""Compile the documented Go types and verify that swapped IDs are rejected."""

import re
import subprocess
import tempfile
from pathlib import Path


def main():
    guide = Path(__file__).resolve().parents[1] / "references/type-system.md"
    (snippet,) = re.findall(r"```go\n(.*?)```", guide.read_text(), re.DOTALL)
    with tempfile.TemporaryDirectory() as tmp:
        source = Path(tmp) / "target.go"
        for field in ("AccountID", "InvoiceID"):
            source.write_text(
                f"package example\n{snippet}\n"
                f"var id {field}\nvar target = PaymentTarget{{Account: id}}\n"
            )
            result = subprocess.run(
                ["go", "tool", "compile", source.name],
                cwd=tmp,
                capture_output=True,
                text=True,
                check=False,
            )
            if field == "AccountID":
                result.check_returncode()
            else:
                message = result.stdout + result.stderr
                if not result.returncode or not all(
                    word in message for word in ("InvoiceID", "AccountID", "cannot use")
                ):
                    raise AssertionError(f"Expected a type mismatch, got {message!r}")


if __name__ == "__main__":
    main()
