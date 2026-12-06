# Task Specification: Structured Help Formatting (`HelpFormatter`)

## Domain Area
Terminal Help & Usage Rendering (`src/click/formatting.py`)

## Background & Objective
Click's `HelpFormatter` currently supports basic section contexts, headings, definition lists, and wrapped text. However, modern CLI applications often require more structured formatting controls, such as categorized/grouped sections (e.g., grouping commands or options by custom categories with ordering) and visual metadata badges (e.g., tags like `[experimental]`, `[deprecated]`, or `[security]`) rendered alongside help entries.

Your task is to extend `HelpFormatter` in `src/click/formatting.py` with two new capabilities:
1. **Metadata Badges**: Support formatting text or definition list items with visual badges.
2. **Structured Section Grouping**: Provide a robust mechanism for rendering grouped sections with optional sorting or category headers.

---

## Detailed Requirements

### 1. Metadata Badges (`write_badge` or badge support in `HelpFormatter`)
Add a method or formatting helper to `HelpFormatter` named `write_badge(self, text: str, badge: str, style_hint: str | None = None)` or extend definition list / text writing to support badge rendering. 
Specifically, implement a method on `HelpFormatter`:
```python
def write_badge(self, text: str, badge: str) -> None:
```
- Writes a line or entry containing a main text string accompanied by a formatted metadata badge (e.g., `[badge]`).
- Respects current indentation.
- For example, rendering text `"Some option"` with badge `"EXPERIMENTAL"` at current indent should output:
  `"  Some option [EXPERIMENTAL]\n"` (or formatted cleanly according to terminal width constraints and spacing).
- Alternatively or additionally, support `write_dl_with_badges(self, rows: cabc.Iterable[tuple[str, str, str | None]], ...)` or similar where the third tuple item is an optional badge string.

*Let's standardize the exact public API additions to `HelpFormatter`:*
- `write_badge(self, text: str, badge: str) -> None`: Writes a single indented line with `text` left-aligned and `badge` right-aligned or inline depending on width/formatting standards. To keep it robust and predictable:
  Rendered format: `f"{'':>{self.current_indent}}{text} [{badge}]\n"`, or formatted such that the badge is clearly separated.

### 2. Structured Section Grouping (`grouped_section` context manager)
Add a context manager `grouped_section` to `HelpFormatter`:
```python
@contextmanager
def grouped_section(self, name: str, category: str | None = None, sort_key: cabc.Callable[[Any], Any] | None = None) -> cabc.Generator[None]:
```
- Acts similarly to `section(name)`, but allows grouping related items or sub-sections under named categories or with automatic sorting of entries written within the block.
- If `category` is provided, it can render a sub-heading or category tag (e.g., `name (category):` or indented category header).
- Even simpler and robust: A context manager or helper method `group(self, category_name: str)` that creates a distinct subsection block for options or commands belonging to a specific category.

Let's define the exact requirements for `grouped_section`:
```python
@contextmanager
def grouped_section(self, name: str, category: str | None = None) -> cabc.Generator[None]:
    """Similar to section(), but supports an optional category label
    displayed alongside the section heading.
    """
    self.write_paragraph()
    heading = f"{name} ({category})" if category else name
    self.write_heading(heading)
    self.indent()
    try:
        yield
    finally:
        self.dedent()
```

### 3. Integration & Verification
- All new methods must be fully integrated into `HelpFormatter`.
- Must be fully tested using `CliRunner` and direct unit tests against `HelpFormatter` in `tests/test_feature_structured_formatting.py`.
- Ensure all existing Click tests and formatting tests continue to pass without regression.

---

## Edge Cases to Handle
1. Empty badges or `None` badges should not print trailing empty brackets `[]`.
2. Extremely long texts combined with badges should wrap correctly without breaking terminal width constraints.
3. Nested `grouped_section` calls must correctly manage indentation and spacing.
