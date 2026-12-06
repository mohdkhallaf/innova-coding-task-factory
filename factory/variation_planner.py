from dataclasses import dataclass


@dataclass(frozen=True)
class VariationAxis:
    axis_id: str
    slug: str
    target_module: str
    domain_area: str
    behavioral_constraint: str
    regression_anchor: str


FIVE_DISTINCT_AXES: list[VariationAxis] = [
    VariationAxis(
        axis_id="AXIS-01",
        slug="param-type-coercion-policy",
        target_module="src/click/types.py",
        domain_area="Parameter Type Validation & Coercion",
        behavioral_constraint=(
            "Introduce a new composable ParamType rule or constraint flag that alters value "
            "validation, normalization, and BadParameter error diagnostics without breaking "
            "existing built-in types (IntRange, Choice, Path)."
        ),
        regression_anchor="tests/test_types.py",
    ),
    VariationAxis(
        axis_id="AXIS-02",
        slug="group-lifecycle-hook-ordering",
        target_module="src/click/core.py",
        domain_area="Command & Group Execution Lifecycle",
        behavioral_constraint=(
            "Add a deterministic execution hook or subcommand resolution rule on click.Group / "
            "click.Context that governs pre/post invocation state propagation across nested groups."
        ),
        regression_anchor="tests/test_chain.py",
    ),
    VariationAxis(
        axis_id="AXIS-03",
        slug="envvar-precedence-resolution",
        target_module="src/click/core.py",
        domain_area="Environment Variable & Default Source Precedence",
        behavioral_constraint=(
            "Extend ParameterSource / environment variable resolution rules (e.g., fallback chains, "
            "prefix scoping, or empty-string handling) while preserving ParameterSource tracking."
        ),
        regression_anchor="tests/test_options.py",
    ),
    VariationAxis(
        axis_id="AXIS-04",
        slug="help-formatter-layout-contract",
        target_module="src/click/formatting.py",
        domain_area="Terminal Help & Usage Rendering",
        behavioral_constraint=(
            "Add a structured formatting capability to HelpFormatter (e.g., custom section grouping, "
            "metadata badges, or width-aware wrapping rules) verified via CliRunner output."
        ),
        regression_anchor="tests/test_formatting.py",
    ),
    VariationAxis(
        axis_id="AXIS-05",
        slug="shell-completion-candidate-filtering",
        target_module="src/click/shell_completion.py",
        domain_area="Shell Completion Protocol & Filtering",
        behavioral_constraint=(
            "Enhance CompletionItem generation or shell completion filtering rules with contextual "
            "metadata/matching behavior across bash/zsh/fish completion adapters."
        ),
        regression_anchor="tests/test_shell_completion.py",
    ),
]
