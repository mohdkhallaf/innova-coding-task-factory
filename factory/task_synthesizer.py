import os
import re
import subprocess
import tempfile
import time
from pathlib import Path
import requests
from factory.variation_planner import VariationAxis


SYSTEM_PROMPT = """You are a senior Python benchmark architect building realistic feature-development tasks for `pallets/click`.
Rules:
1. Must be a NEW feature or intentional behavioral extension (NO bug fixes).
2. Must NOT exist upstream at the baseline commit.
3. Must NOT require network access, external services, or real credentials.
4. `instruction.md` is the ONLY file visible to the evaluated AI agent—write clear, unambiguous functional specifications, edge cases, and public API signatures without leaking the implementation.
5. Output your response using ONLY these exact delimiter tags (NO JSON, NO markdown fences around the whole output):

<TITLE>
Short descriptive task title
</TITLE>
<INSTRUCTION>
Complete markdown specification for instruction.md
</INSTRUCTION>
<MODIFIED_CODE>
Complete, valid Python source code of the target module with the new feature implemented cleanly while preserving all existing functionality.
</MODIFIED_CODE>
<TEST_PATH>
tests/test_feature_your_slug.py
</TEST_PATH>
<TEST_CODE>
Complete, valid pytest file testing the new feature and edge cases.
</TEST_CODE>
<TEST_NODEIDS>
tests/test_feature_your_slug.py::test_name_1
tests/test_feature_your_slug.py::test_name_2
</TEST_NODEIDS>
"""


class TaskSynthesizer:
    """Synthesizes a complete feature task using delimiter tags and computes exact git diffs."""

    def __init__(self, model_provider: str = "google", model_name: str = "gemini-3.5-flash-lite", temperature: float = 0.2):
        self.model_provider = model_provider
        self.model_name = model_name
        self.temperature = temperature

    def synthesize(self, axis: VariationAxis, module_source: str, repo_dir: Path) -> dict:
        full_source = (repo_dir / axis.target_module).read_text(encoding="utf-8")
        user_prompt = (
            f"Axis ID: {axis.axis_id}\n"
            f"Target Module: {axis.target_module}\n"
            f"Domain Area: {axis.domain_area}\n"
            f"Behavioral Requirement: {axis.behavioral_constraint}\n\n"
            f"Complete Current Source of `{axis.target_module}`:\n```python\n{full_source}\n```\n\n"
            "Generate the feature task using the exact XML delimiter tags specified."
        )
        raw_text = self._call_llm(user_prompt)
        parsed = self._parse_tagged_response(raw_text)

        solution_patch, test_patch = self._build_exact_git_patches(
            repo_dir=repo_dir,
            target_module=axis.target_module,
            modified_code=parsed["modified_module_code"],
            test_file_path=parsed["test_file_path"],
            test_file_code=parsed["test_file_code"],
        )

        self._verify_patches_apply_cleanly(repo_dir, solution_patch, test_patch)
        time.sleep(8)

        return {
            "title": parsed["title"],
            "instruction_md": parsed["instruction_md"],
            "solution_patch": solution_patch,
            "test_patch": test_patch,
            "new_test_nodeids": parsed["new_test_nodeids"],
        }

    def _extract_tag(self, text: str, tag: str) -> str:
        match = re.search(rf"<{tag}>\s*(.*?)\s*</{tag}>", text, flags=re.DOTALL)
        if not match:
            raise ValueError(f"Missing <{tag}>...</{tag}> block in model output.")
        content = match.group(1).strip()
        content = re.sub(r"^```(?:python|markdown|md)?\s*\n|\n```$", "", content)
        return content.strip()

    def _parse_tagged_response(self, text: str) -> dict:
        title = self._extract_tag(text, "TITLE").splitlines()[0].strip()
        instruction_md = self._extract_tag(text, "INSTRUCTION")
        modified_code = self._extract_tag(text, "MODIFIED_CODE")
        test_file_path = self._extract_tag(text, "TEST_PATH").splitlines()[0].strip()
        test_file_code = self._extract_tag(text, "TEST_CODE")
        nodeids_raw = self._extract_tag(text, "TEST_NODEIDS")
        new_test_nodeids = [
            line.strip().lstrip("- ").strip()
            for line in nodeids_raw.splitlines()
            if "::" in line
        ]
        if not new_test_nodeids:
            raise ValueError("No valid pytest nodeids found in <TEST_NODEIDS>.")
        return {
            "title": title,
            "instruction_md": instruction_md,
            "modified_module_code": modified_code,
            "test_file_path": test_file_path,
            "test_file_code": test_file_code,
            "new_test_nodeids": new_test_nodeids,
        }

    def _build_exact_git_patches(
        self,
        repo_dir: Path,
        target_module: str,
        modified_code: str,
        test_file_path: str,
        test_file_code: str,
    ) -> tuple[str, str]:
        target_path = repo_dir / target_module
        original_code = target_path.read_text(encoding="utf-8")
        test_path = repo_dir / test_file_path

        try:
            target_path.write_text(modified_code.rstrip() + "\n", encoding="utf-8")
            sol_proc = subprocess.run(
                ["git", "diff", "--", target_module],
                cwd=repo_dir,
                capture_output=True,
                text=True,
                check=True,
            )
            solution_patch = sol_proc.stdout
        finally:
            target_path.write_text(original_code, encoding="utf-8")

        if not solution_patch.strip():
            raise ValueError("Generated solution_patch is empty; model made no changes.")

        try:
            test_path.parent.mkdir(parents=True, exist_ok=True)
            test_path.write_text(test_file_code.rstrip() + "\n", encoding="utf-8")
            subprocess.run(["git", "add", "-N", test_file_path], cwd=repo_dir, check=True)
            tst_proc = subprocess.run(
                ["git", "diff", "--", test_file_path],
                cwd=repo_dir,
                capture_output=True,
                text=True,
                check=True,
            )
            test_patch = tst_proc.stdout
        finally:
            subprocess.run(["git", "reset", "--", test_file_path], cwd=repo_dir, check=False)
            if test_path.exists():
                test_path.unlink()

        if not test_patch.strip():
            raise ValueError("Generated test_patch is empty.")

        return solution_patch, test_patch

    def _call_llm(self, user_prompt: str) -> str:
        api_key = os.environ.get("GEMINI_API_KEY") or os.environ["OPENAI_API_KEY"]
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model_name}:generateContent"
        resp = requests.post(
            url,
            headers={
                "x-goog-api-key": api_key,
                "Content-Type": "application/json",
            },
            json={
                "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
                "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
                "generationConfig": {
                    "temperature": self.temperature,
                },
            },
            timeout=180,
        )
        resp.raise_for_status()
        parts = resp.json()["candidates"][0]["content"]["parts"]
        return "".join(p.get("text", "") for p in parts if "text" in p).strip()

    def _verify_patches_apply_cleanly(self, repo_dir: Path, solution_patch: str, test_patch: str) -> None:
        """Dry-runs git apply --check before packaging."""
        with tempfile.TemporaryDirectory() as tmp:
            sol_file = Path(tmp) / "solution.patch"
            tst_file = Path(tmp) / "test.patch"
            sol_file.write_text(solution_patch, encoding="utf-8")
            tst_file.write_text(test_patch, encoding="utf-8")
            subprocess.run(["git", "apply", "--check", str(sol_file)], cwd=repo_dir, check=True)
            subprocess.run(["git", "apply", "--check", str(tst_file)], cwd=repo_dir, check=True)
