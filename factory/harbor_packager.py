import json
from pathlib import Path
from factory.variation_planner import VariationAxis


DOCKERFILE_TEMPLATE = """FROM python:3.11-slim

RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/*

WORKDIR /workspace
RUN git clone https://github.com/pallets/click.git /workspace \
    && git checkout {base_commit} \
    && pip install --no-cache-dir -e . pytest

CMD ["/bin/bash"]
"""

TASK_TOML_TEMPLATE = """version = "0.25.0"

[metadata]
name = "{task_name}"
title = "{title}"
author = "Innova (Innovative Nova Star)"
license = "BSD-3-Clause"
repository = "https://github.com/pallets/click"
base_commit = "{base_commit}"
axis_id = "{axis_id}"
language = "python"
test_runner = "pytest"

[environment]
dockerfile = "environment/Dockerfile"
workdir = "/workspace"

[verifier]
test_script = "tests/run_tests.sh"
timeout_sec = 300
"""

RUN_TESTS_SH = """#!/usr/bin/env bash
set -euo pipefail

cd /workspace
git apply /tests/test.patch
pytest -q
"""

SOLVE_SH = """#!/usr/bin/env bash
set -euo pipefail

cd /workspace
git apply /solution/fix.patch
"""


class HarborPackager:
    """Emits a strict Harbor v0.25.x compliant task package directory."""

    def __init__(self, out_root: Path, base_commit: str):
        self.out_root = out_root
        self.base_commit = base_commit

    def write_package(
        self,
        index: int,
        axis: VariationAxis,
        task_data: dict,
        regression_tests: list[str],
    ) -> Path:
        task_name = f"click-task-{index:02d}-{axis.slug}"
        task_dir = self.out_root / task_name

        (task_dir / "environment").mkdir(parents=True, exist_ok=True)
        (task_dir / "solution").mkdir(parents=True, exist_ok=True)
        (task_dir / "tests").mkdir(parents=True, exist_ok=True)

        (task_dir / "instruction.md").write_text(task_data["instruction_md"].strip() + "\n", encoding="utf-8")

        safe_title = task_data["title"].replace('"', "'")
        (task_dir / "task.toml").write_text(
            TASK_TOML_TEMPLATE.format(
                task_name=task_name,
                title=safe_title,
                base_commit=self.base_commit,
                axis_id=axis.axis_id,
            ),
            encoding="utf-8",
        )

        (task_dir / "environment" / "Dockerfile").write_text(
            DOCKERFILE_TEMPLATE.format(base_commit=self.base_commit),
            encoding="utf-8",
        )

        (task_dir / "solution" / "fix.patch").write_text(task_data["solution_patch"], encoding="utf-8")
        solve_sh = task_dir / "solution" / "solve.sh"
        solve_sh.write_text(SOLVE_SH, encoding="utf-8")
        solve_sh.chmod(0o755)

        (task_dir / "tests" / "test.patch").write_text(task_data["test_patch"], encoding="utf-8")
        (task_dir / "tests" / "fail_to_pass.json").write_text(
            json.dumps(task_data["new_test_nodeids"], indent=2) + "\n",
            encoding="utf-8",
        )
        (task_dir / "tests" / "pass_to_pass.json").write_text(
            json.dumps(regression_tests, indent=2) + "\n",
            encoding="utf-8",
        )
        run_tests = task_dir / "tests" / "run_tests.sh"
        run_tests.write_text(RUN_TESTS_SH, encoding="utf-8")
        run_tests.chmod(0o755)

        return task_dir
