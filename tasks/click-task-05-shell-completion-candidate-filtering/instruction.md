# Instruction

Extend Click's shell completion protocol in `src/click/shell_completion.py` to support advanced item filtering and sorting metadata across completion adapters.

## Requirements

1. **CompletionItem Extensions (`CompletionItem`)**:
   - Add support for optional `priority` (integer, default `0`) and `match_case` (boolean, default `True` or `None`) metadata attributes via `__init__` and `__getattr__`.

2. **ShellComplete Filtering & Sorting Hook**:
   - Add a method on `ShellComplete`: `filter_completions(self, completions: list[CompletionItem[str]], incomplete: str) -> list[CompletionItem[str]]`.
   - By default, `filter_completions` filters out completion items whose `value` does not start with (or contain, depending on matching rules) `incomplete` if `incomplete` is non-empty, and sorts items descending by `priority` (preserving relative order for items with equal priority).
   - Update `ShellComplete.complete()` to call `filter_completions` before formatting and returning completions.

3. **Shell Script Adaptation**:
   - Ensure Bash, Zsh, Fish, and PowerShell scripts and formatters correctly propagate and respect item metadata and filtering.
