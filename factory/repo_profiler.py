import subprocess
from pathlib import Path


class RepoProfiler:
    """Clones pallets/click at a verified baseline commit and profiles its test suite."""

    def __init__(self, repo_url: str, base_commit: str, workdir: str = "/tmp/click_baseline"):
        self.repo_url = repo_url
        self.base_commit = base_commit
        self.workdir = Path(workdir)

    def prepare_repo(self) -> str:
        if not self.workdir.exists():
            subprocess.run(["git", "clone", self.repo_url, str(self.workdir)], check=True)
        subprocess.run(["git", "fetch", "--all", "--tags"], cwd=self.workdir, check=True)
        subprocess.run(["git", "checkout", self.base_commit], cwd=self.workdir, check=True)
        resolved_sha = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=self.workdir, text=True
        ).strip()
        assert len(resolved_sha) == 40, f"Invalid 40-char SHA: {resolved_sha}"
        self.base_commit = resolved_sha
        return resolved_sha

    def discover_regression_tests(self) -> list[str]:
        """Collects existing pytest files at base_commit for pass_to_pass.json."""
        test_dir = self.workdir / "tests"
        return sorted([str(p.relative_to(self.workdir)) for p in test_dir.glob("test_*.py")])

    def extract_module_context(self) -> dict[str, str]:
        """Reads core Click modules to ground LLM task synthesis in real APIs."""
        target_modules = [
            "src/click/core.py",
            "src/click/decorators.py",
            "src/click/types.py",
            "src/click/formatting.py",
            "src/click/shell_completion.py",
        ]
        context = {}
        for rel_path in target_modules:
            full_path = self.workdir / rel_path
            if full_path.exists():
                context[rel_path] = full_path.read_text(encoding="utf-8")[:12000]
        return context
