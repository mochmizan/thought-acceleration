# Contributing to Thought Acceleration

Thank you for considering a contribution. This skill is designed to stay lean and focused.

## Principles

1. **Keep SKILL.md under 500 lines.** If it grows, extract content to `references/`.
2. **Examples teach better than schemas.** Add reasoning traces to `examples.md`, not inline YAML spec documents.
3. **One hop per iteration.** The recurrent loop's power comes from composable steps. Do not add multi-hop shortcuts.
4. **No eval infrastructure in the skill.** Hermes Agent handles testing through its native conversation loop and memory. Do not port Claude Code-style eval viewers or benchmark scripts.
5. **Optional scripts only.** Anything in `scripts/` must degrade gracefully if unavailable.

## What to Contribute

- **New example traces** in `references/examples.md` — especially edge cases (overthinking, confidence decay, unusual domains)
- **Divergence check improvements** in `scripts/divergence_check.py` — new heuristics for detecting reasoning degradation
- **Theory updates** in `references/loop_theory.md` — new research on recurrent-depth transformers
- **Bug fixes** in `SKILL.md` — prompt refinements that improve YAML consistency or halt reliability

## What NOT to Contribute

- Standalone testing frameworks or eval pipelines
- GAN evaluator logic inside the recurrent loop
- Pipeline-style reasoning stages (Decompose → Analyze → Challenge → Synthesize) — this is a different pattern
- Dependencies that require `pip install`

## Pull Request Process

1. Fork the repository
2. Make your changes in a feature branch
3. Test the skill manually with Hermes Agent on at least 3 complex reasoning queries
4. Ensure `divergence_check.py` still runs without errors: `python scripts/divergence_check.py --prev "test" --curr "test" --step "test"`
5. Submit PR with a description of what changed and why

## Questions?

Open an issue. The skill is intentionally minimal — if your idea adds significant complexity, it may be better as a separate skill that chains with Thought Acceleration rather than modifying this one.
