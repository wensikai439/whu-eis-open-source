# -*- coding: utf-8 -*-
from __future__ import annotations

import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = [
    "make_all_in_one_review_docx.py",
]


def run_one(script_name: str) -> tuple[bool, str]:
    script_path = ROOT / "py_scripts" / script_name
    try:
        proc = subprocess.run(
            [sys.executable, str(script_path)],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="ignore",
            check=False,
        )
    except Exception as exc:
        return False, f"{script_name}: exception={exc}"
    if proc.returncode != 0:
        return False, f"{script_name}: failed rc={proc.returncode}\n{proc.stderr.strip()}"
    out = proc.stdout.strip().splitlines()
    last = out[-1] if out else "(no output)"
    return True, f"{script_name}: ok -> {last}"


def safe_text(s: str) -> str:
    enc = sys.stdout.encoding or "utf-8"
    return s.encode(enc, errors="replace").decode(enc, errors="replace")


def main() -> None:
    print(safe_text("== Build All 高频电子线路复习文档 =="))
    ok_count = 0
    fail_count = 0
    for name in SCRIPTS:
        ok, msg = run_one(name)
        print(safe_text(msg))
        if ok:
            ok_count += 1
        else:
            fail_count += 1
    print(safe_text(f"== summary: ok={ok_count}, fail={fail_count} =="))
    if fail_count:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
