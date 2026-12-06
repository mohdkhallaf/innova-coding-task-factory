# Technical Design & Architecture Specification
**Team:** Innova (Innovative Nova Star)  
**Track:** Track 1 — Coding Task Factory  
**Target Repository:** `pallets/click`  
**Evaluation Harness:** Harbor `v0.25.x` (`harbor==0.25.*`)

---

## 1. Architectural Overview & Core Assumptions
- **Single-Ecosystem Determinism:** Selecting `pallets/click` keeps both the generator pipeline and the target execution environment inside Python 3.11+ with `pytest`, avoiding cross-toolchain container bloat and ensuring fast, reproducible Docker builds.
- **Strict Baseline Pinning:** Every generated task checks out the exact verified 40-character commit SHA (`base_commit` in `task.toml`) where the upstream `pytest` suite passes 100%.
- **Zero Data Leakage Contract:** `instruction.md` is strictly isolated from `solution/fix.patch` and `tests/test.patch`. Evaluated AI coding agents receive only `instruction.md` and the unmodified `/workspace` repository.

## 2. Five-Axis Task Variation Strategy
To guarantee substantively distinct tasks rather than superficial rewording, `factory/variation_planner.py` enforces five orthogonal architectural axes across `pallets/click`:
1. **Parameter Type Coercion & Validation (`src/click/types.py`):** Custom composable validation rules and `BadParameter` diagnostics.
2. **Command & Group Execution Lifecycle (`src/click/core.py`):** Subcommand invocation hooks and context propagation across nested `click.Group` hierarchies.
3. **Environment Variable & Source Precedence (`src/click/core.py`):** Extended `ParameterSource` fallback chains and prefix scoping rules.
4. **Help & Usage Formatter Contracts (`src/click/formatting.py`):** Width-aware layout extensions and metadata section rendering verified via `CliRunner`.
5. **Shell Completion Candidate Filtering (`src/click/shell_completion.py`):** Contextual `CompletionItem` filtering across bash, zsh, and fish adapters.

## 3. Automated Validation & Mutation Evidence
Every packaged task must pass the dual Harbor v0.25.x Docker verification gates before export:
- **Baseline (`nop`) Gate:** Runs `harbor run -p <task_dir> -a nop -k 1 -o <out_dir> --no-delete -y` on the untouched repo. Proves `fail_to_pass.json` tests fail (`reward == 0.0`) while `pass_to_pass.json` regression checks remain intact.
- **Oracle (`oracle`) Gate:** Applies `solution/fix.patch` inside Docker and runs `harbor run -p <task_dir> -a oracle -k 1 -o <out_dir> --no-delete -y`. Proves 100% pass across both feature and regression tests (`reward == 1.0`).
- **Mutation Testing Audit:** `scripts/mutation_audit.py` injects targeted AST/operator faults into `solution/fix.patch` and re-runs Harbor to prove feature tests reject flawed implementations.

## 4. Declared Tools & Models
- **Container & Evaluation Runtime:** Docker + Harbor CLI `v0.25.x` (`harbor==0.25.*`)
- **Target Codebase & Test Runner:** `pallets/click` + `pytest`
- **Task Synthesis LLM:** Configurable via `config.yaml` (`gpt-4o` or Claude via environment variables `OPENAI_API_KEY` / `ANTHROPIC_API_KEY`).
