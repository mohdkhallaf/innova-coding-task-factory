Extend Click's parameter source and environment variable resolution mechanism to support robust fallback chains, enhanced prefix scoping, and specialized empty-string handling while preserving accurate `ParameterSource` tracking.

### Functional Requirements

1. **Environment Variable Fallback Chains (`envvar` sequence)**:
   - When a parameter is configured with a sequence of environment variable names via `envvar`, Click evaluates them in order.
   - If an environment variable in the sequence is present in `os.environ` but has an empty string value (`""`), Click must continue down the chain to check subsequent environment variables rather than immediately short-circuiting or returning `None` (subject to existing semantics where empty strings are normally ignored, but now enabling traversal of multiple configured fallback variables).
   - If a non-empty value is found, it is used, and `ParameterSource.ENVIRONMENT` is recorded.

2. **Hierarchical Prefix Scoping (`auto_envvar_prefix`)**:
   - Enhance nested context environment variable prefix expansion. When subcommands are invoked within nested groups where `auto_envvar_prefix` is inherited or defined, options can resolve environment variables through compound hierarchical prefixes (e.g., `PARENT_SUBCMD_OPTION`).
   - If an explicit `envvar` is not set on an option, but `Context.auto_envvar_prefix` is active, Click constructs candidate environment variables following both the direct prefix lookup (`PREFIX_OPTION`) and, when part of a subcommand hierarchy, parent-scoped prefix variants, ensuring proper fallback scoping.

3. **Empty-String and Whitespace Environment Handling**:
   - Refine `resolve_envvar_value` and `value_from_envvar` such that whitespace-only or empty environment variable values are correctly distinguished when fallback chains are specified, allowing scripts to gracefully fall back to secondary environment variables or default values when primary configuration variables are blank/unset.

4. **ParameterSource Integrity**:
   - Ensure that regardless of whether a value is resolved from the primary `envvar`, a fallback `envvar` in a sequence, or an `auto_envvar_prefix` lookup, the parameter's source is correctly tracked as `ParameterSource.ENVIRONMENT`.
