#!/usr/bin/env python3
import argparse
import json
import subprocess
from pathlib import Path


def run_harbor_gate(task_dir: Path, agent: str, out_dir: Path) -> dict:
    cmd = [
        "harbor",
        "run",
        "-p",
        str(task_dir),
        "-a",
        agent,
        "-k",
        "1",
        "-o",
        str(out_dir),
        "--no-delete",
        "-y",
    ]
    print(f"[>] Executing: {' '.join(cmd)}")
    proc = subprocess.run(cmd, capture_output=True, text=True)
    return {
        "task": task_dir.name,
        "agent": agent,
        "returncode": proc.returncode,
        "stdout": proc.stdout[-4000:],
        "stderr": proc.stderr[-4000:],
    }


def main():
    parser = argparse.ArgumentParser(description="Run Harbor v0.25.x nop & oracle validation matrix")
    parser.add_argument("--tasks-dir", default="tasks")
    parser.add_argument("--evidence-dir", default="validation_evidence")
    args = parser.parse_args()

    tasks_dir = Path(args.tasks_dir)
    evidence_dir = Path(args.evidence_dir)
    evidence_dir.mkdir(parents=True, exist_ok=True)

    summary = []
    for task_dir in sorted(p for p in tasks_dir.iterdir() if p.is_dir()):
        nop_out = evidence_dir / task_dir.name / "nop"
        oracle_out = evidence_dir / task_dir.name / "oracle"

        nop_res = run_harbor_gate(task_dir, "nop", nop_out)
        oracle_res = run_harbor_gate(task_dir, "oracle", oracle_out)

        summary.append(
            {
                "task": task_dir.name,
                "nop_expected_reward": 0.0,
                "nop_exit_code": nop_res["returncode"],
                "oracle_expected_reward": 1.0,
                "oracle_exit_code": oracle_res["returncode"],
            }
        )
        (evidence_dir / f"{task_dir.name}_logs.json").write_text(
            json.dumps({"nop": nop_res, "oracle": oracle_res}, indent=2),
            encoding="utf-8",
        )

    report_path = evidence_dir / "harbor_validation_matrix.json"
    report_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"[+] Validation matrix saved to {report_path}")


if __name__ == "__main__":
    main()
