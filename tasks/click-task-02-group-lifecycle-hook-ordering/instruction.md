# Feature Specification: Deterministic Command Invocation Lifecycle Hooks and State Propagation Rules for Nested Groups

## Domain Area
Command & Group Execution Lifecycle

## Overview
This feature introduces a robust, deterministic lifecycle hook mechanism and explicit state propagation rules on `click.Group` and `click.Context`. It enables parent groups and nested multi-level command groups to reliably intercept, modify, or inspect pre-invocation and post-invocation execution states (including argument parsing, parameter contexts, and return values/exceptions) without fragile monkey-patching or manual context traversal.

## Detailed Requirements

### 1. New Methods and Hooks on `click.Group`
Add the following methods and configuration options to `click.Group`:

- **`before_invoke(self, ctx: Context) -> None`**: 
  A lifecycle hook method called immediately *after* option parsing and context setup for the group, but *before* its own callback or any subcommand is invoked. Subclasses or decorated hooks can override or attach to this.
- **`after_invoke(self, ctx: Context, rv: t.Any) -> t.Any`**: 
  A lifecycle hook method called immediately *after* the group's command or subcommand execution finishes successfully. It receives the invocation return value (or list of return values in chain mode) and can inspect or transform it before result processing or exit.
- **`@group.before_invocation` / `@group.after_invocation` decorators**:
  Provide decorators on `click.Group` instances (similar to `result_callback`) that allow registering arbitrary user callables as pre-invocation or post-invocation hooks.
  - `@group.before_invocation`: Decorated function signature should accept `(ctx: Context)`.
  - `@group.after_invocation`: Decorated function signature should accept `(ctx: Context, result: t.Any) -> t.Any` (or return a modified result). Multiple registered hooks should execute in declaration order (for `before_invocation`) or nested chaining order (for `after_invocation`).

### 2. State Propagation Control via Context and Group Settings
- Add a boolean flag `propagate_state: bool = False` to `click.Group.__init__` and corresponding `Context` propagation attributes.
- When `propagate_state=True` on a parent `Group`, any modifications to `ctx.meta`, custom objects in `ctx.obj` (if mutable or propagated), or explicit shared context flags during `before_invoke` or group callback execution are deterministically synchronized down to all nested sub-contexts (`sub_ctx`) before subcommand invocation.
- Ensure that exception propagation across nested group boundaries preserves full traceback integrity and triggers `call_on_close` / `with_resource` cleanup handlers in correct LIFO order across nested context managers.

### 3. Edge Cases & Error Handling
- If a `before_invoke` hook raises a `ClickException`, `UsageError`, or `Abort`, execution must halt immediately without invoking subcommands or `after_invoke` hooks, ensuring proper context cleanup.
- If multiple `before_invocation` or `after_invocation` decorators are stacked, they must execute deterministically (FIFO for `before`, LIFO/nested folding for `after`).
- If `chain=True` is enabled on a `Group`, `after_invocation` hooks receive the complete list of accumulated return values from all chained subcommands.
