#!/usr/bin/env python3
import argparse
import sys
from pathlib import Path
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from factory.repo_profiler import RepoProfiler
from factory.variation_planner import FIVE_DISTINCT_AXES
from factory.task_synthesizer import TaskSynthesizer
from factory.harbor_packager import HarborPackager


def main():
    parser = argparse.ArgumentParser(description="Innova Coding Task Factory (Harbor v0.25.x)")
    parser.add_argument("--config", default="config.yaml", help="Path to config.yaml")
    parser.add_argument("--count", type=int, default=5, help="Number of distinct tasks to generate")
    parser.add_argument("--out-dir", default="tasks", help="Output directory for Harbor task packages")
    args = parser.parse_args()

    cfg = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))
    repo_cfg = cfg["repository"]
    gen_cfg = cfg["generation"]

    profiler = RepoProfiler(repo_cfg["url"], repo_cfg["base_commit"])
    resolved_sha = profiler.prepare_repo()
    print(f"[+] Verified baseline commit: {resolved_sha}")

    regression_tests = profiler.discover_regression_tests()
    module_context = profiler.extract_module_context()

    synthesizer = TaskSynthesizer(
        model_provider=gen_cfg["model_provider"],
        model_name=gen_cfg["model_name"],
        temperature=gen_cfg["temperature"],
    )
    packager = HarborPackager(Path(args.out_dir), resolved_sha)

    axes = FIVE_DISTINCT_AXES[: args.count]
    for idx, axis in enumerate(axes, start=1):
        print(f"[*] Synthesizing Task {idx}/{len(axes)} [{axis.axis_id}: {axis.slug}]...")
        src = module_context.get(axis.target_module, "")
        for attempt in range(1, gen_cfg["max_retries"] + 1):
            try:
                task_data = synthesizer.synthesize(axis, src, profiler.workdir)
                pkg_path = packager.write_package(idx, axis, task_data, regression_tests)
                print(f"[+] Packaged Harbor task -> {pkg_path}")
                break
            except Exception as exc:
                print(f"[!] Attempt {attempt} failed for {axis.slug}: {exc}")
                if attempt == gen_cfg["max_retries"]:
                    raise


if __name__ == "__main__":
    main()
