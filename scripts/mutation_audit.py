#!/usr/bin/env python3
"""Mutation testing harness: mutates solution/fix.patch to verify feature tests reject buggy code."""
import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path


MUTATIONS = [
    ("invert_equality", "==", "!="),
    ("flip_boolean_true", "True", "False"),
    ("zero_return", "return ", "return None # mutated: "),
]


def mutate_patch(patch_text: str, old: str, new: str) -> str | None:
    lines = patch_text.splitlines()
    mutated = False
    out = []
    for line in lines:
        if line.startswith("+") and not line.startswith("+++") and old in line and not mutated:
            out.append(line.replace(old, new, 1))
            mutated = True
        else:
            out.append(line)
    return "\n".join(out) + "\n" if mutated else None


def main():
    parser = argparse.ArgumentParser(description="Run mutation audit on generated Harbor task tests")
    parser.add_argument("--tasks-dir", default="tasks")
    parser.add_argument("--evidence-dir", default="validation_evidence")
    args = parser.parse_args()

    results = []
    for task_dir in sorted(p for p in Path(args.tasks_dir).iterdir() if p.is_dir()):
        patch_file = task_dir / "solution" / "fix.patch"
        orig_patch = patch_file.read_text(encoding="utf-8")
        for mut_name, old, new in MUTATIONS:
            mutated_patch = mutate_patch(orig_patch, old, new)
            if not mutated_patch:
                continue
            with tempfile.TemporaryDirectory() as tmp:
                tmp_task = Path(tmp) / task_dir.name
                shutil.copytree(task_dir, tmp_task)
                (tmp_task / "solution" / "fix.patch").write_text(mutated_patch, encoding="utf-8")
                proc = subprocess.run(
                    ["harbor", "run", "-p", str(tmp_task), "-a", "oracle", "-k", "1", "-y"],
                    capture_output=True,
                    text=True,
                )
                results.append(
                    {
                        "task": task_dir.name,
                        "mutation": mut_name,
                        "mutant_killed": proc.returncode != 0 or "1.0" not in proc.stdout,
                    }
                )
                break

    out_path = Path(args.evidence_dir) / "mutation_audit_report.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"[+] Mutation audit report saved to {out_path}")


if __name__ == "__main__":
    main()
