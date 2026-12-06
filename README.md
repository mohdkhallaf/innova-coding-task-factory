# Innova Coding Task Factory (Harbor v0.25.x)

Automated feature-development task generation and validation pipeline built by **Innova (Innovative Nova Star)** for **Track 1: Coding Task Factory** of the Innodata AI Hackathon.

## Overview
- **Target Repository:** `pallets/click` (Python CLI toolkit, tested with `pytest`)
- **Baseline Commit:** Verified release commit (`8.1.8` / configurable 40-char SHA in `config.yaml`)
- **Benchmark Framework:** Harbor `v0.25.x` (`harbor==0.25.*`)
- **Task Variation Strategy:** 5 substantively distinct architectural axes across CLI core, parameter typing, formatting, lifecycle hooks, and shell completion.

## Prerequisites
1. **Docker Desktop / Docker Engine** running locally.
2. **Python 3.11+**
3. **Harbor CLI v0.25.x:**
   ```bash
   pip install -r requirements.txt
   ```
4. **LLM API Key** (set in environment variables):
   ```bash
   export OPENAI_API_KEY="your-key"
   # or ANTHROPIC_API_KEY="your-key"
   ```

## Quickstart

### 1. Generate the 5 Distinct Harbor Task Packages
```bash
python scripts/run_factory.py --config config.yaml --count 5 --out-dir tasks
```

### 2. Run Automated Harbor Validation (`nop` & `oracle` Gates)
```bash
python scripts/validate_harbor.py --tasks-dir tasks --evidence-dir validation_evidence
```
- **Baseline (`nop`):** `harbor run -p <task_dir> -a nop -k 1 -o <out_dir> --no-delete -y` -> expects `reward == 0.0`
- **Oracle (`oracle`):** `harbor run -p <task_dir> -a oracle -k 1 -o <out_dir> --no-delete -y` -> expects `reward == 1.0`

### 3. Run Mutation Testing Audit
```bash
python scripts/mutation_audit.py --tasks-dir tasks --evidence-dir validation_evidence
```
