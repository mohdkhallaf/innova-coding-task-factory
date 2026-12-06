# Task Specification: Parameter Type Transformation and Constraints via Pipe Operator

## Domain Area
Parameter Type Validation & Coercion (`src/click/types.py`)

## Background & Objective
In complex CLI applications, parameter values frequently require additional preprocessing (such as stripping whitespace, lowercasing, casting, or applying custom predicates and constraints) before or after the standard Click `ParamType` conversion. Currently, developers must either subclass existing `ParamType` implementations or write custom callback functions on parameters.

To make parameter types more composable and expressive, introduce a robust composition and constraint system directly on `ParamType` using Python's bitwise OR operator (`|`). This enables chaining transformation rules and validation constraints onto any `ParamType` instance cleanly and idiomatically.

---

## Detailed Requirements

### 1. The `ParamTypeConstraint` / Rule Abstraction
Implement a mechanism or helper class (or extend `ParamType`) that supports:
- **Transformations (Mappers):** Functions/callables applied to the converted value (e.g., `str.strip`, `lambda s: s.upper()`).
- **Predicates (Validators):** Boolean condition functions that inspect the value and raise `BadParameter` if the condition fails.
- **Composition via `__or__` (`|`):** Allowing `ParamType` instances to be piped/combined with callables, predicates, or constraints using the `|` operator (e.g., `INT | (lambda x: x > 0)` or `STRING | str.strip | min_length(3)`).

### 2. Specific Composable Rule Builders & Helpers
Provide public helper functions or classes in `src/click/types.py`:
- `validator(func, message=None)`: Wraps a predicate function `func(value) -> bool`. If it returns `False`, raises a `BadParameter` with an informative or customized message.
- `transformer(func)`: Wraps a transformation function `func(value) -> new_value`.
- Support passing arbitrary unary callables directly through `|` (e.g., if a callable is passed on the right-hand side of `|`, treat it as a transformer or validator depending on signature or convention, or explicitly support validator callables and mapper callables). Specifically:
  - If a callable returns a boolean (or is registered as a validator), validate against it.
  - Otherwise, treat it as a value transformer.
  - Alternatively or additionally, support explicit constraint/rule objects.

*Robust API design expectation:*
When a user does `param_type | rule`, a new composite or wrapped `ParamType` instance is returned, preserving all `ParamType` semantics (`convert`, `name`, `to_info_dict`, etc.) while executing the chained rules sequentially during `convert`.

### 3. Error Diagnostics & `BadParameter`
When a custom validation rule or constraint fails:
- It must raise `click.exceptions.BadParameter`.
- The exception message should be clear and incorporate the failure context.

### 4. Backward Compatibility & Non-Breakage
- All existing parameter types (`IntRange`, `Choice`, `Path`, `File`, `DateTime`, `INT`, `FLOAT`, `STRING`, `BOOL`, `UUID`, `UNPROCESSED`, `Tuple`) must continue to function exactly as before without regression.
- Overloading `__or__` on `ParamType` must not interfere with any existing type operations.

---

## Public API Additions to `src/click/types.py`
- `ParamType.__or__(self, other)`
- `validator(pred: t.Callable[[t.Any], bool], message: str | None = None)`
- `transformer(func: t.Callable[[t.Any], t.Any])`
