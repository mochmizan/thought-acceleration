# Thought Acceleration

A recurrent-depth reasoning skill for [Hermes Agent](https://github.com/NousResearch/hermes-agent). Mimics the inference-time behavior of looped transformers by applying the same reasoning layer iteratively, passing serialized state between passes, with adaptive halting to prevent overthinking.

## The Problem

Standard transformer-based AI has a fixed "thinking budget" per question. A 4-layer model processes "What is 2+2?" and "Prove Fermat's Last Theorem" with the same 4 layers. There is no way to "think longer" on demand.

This skill removes that ceiling.

## The Solution

Inspired by [Loop, Think and Generalize](https://github.com/OSU-NLP-Group/Loop-Think-Generalize) (OSU NLP Group), this skill implements a **recurrent reasoning loop**:

1. **Same prompt, every iteration** — analogous to shared transformer weights
2. **Serialized state passing** — analogous to hidden state vectors
3. **Variable depth at inference** — more loops for harder questions
4. **Adaptive halting** — stop when converged, when confidence decays, or when overthinking is detected

## Installation

1. Clone this repository:
   ```bash
   git clone https://github.com/YOUR_USERNAME/thought-acceleration.git
   ```

2. Copy or symlink the skill folder into your Hermes Agent skills directory:
   ```bash
   cp -r thought-acceleration/thought-acceleration ~/.config/hermes/skills/
   # or wherever your Hermes skills path is configured
   ```

3. Reload Hermes Agent's skill registry.

## Quick Usage

Once installed, Hermes Agent will automatically trigger Thought Acceleration when it detects complex reasoning queries. You can also explicitly invoke it:

```
User: "Alice is Bob's mother. Bob is Carol's father. Carol is Dan's mother. Who is Dan's great-grandmother?"

Hermes: [enters Thought Acceleration mode]
  Iteration 1: Decompose atomic facts
  Iteration 2: Alice → Bob → Carol (grandmother)
  Iteration 3: Alice → Carol → Dan (great-grandmother)
  Halt: stable=true for 2 consecutive iterations

**Answer:** Alice is Dan's great-grandmother.

**Reasoning Trace:**
1. Established Alice as Bob's mother
2. Composed to Alice as Carol's grandmother
3. Composed to Alice as Dan's great-grandmother

**Loop Stats:**
- Iterations used: 3
- Halt reason: converged
- Peak confidence: 0.96
```

## How It Works

### The Recurrent Loop

| Step | Action |
|---|---|
| 1. Assess | Estimate query complexity, set `max_depth` (2–6) |
| 2. Initialize | Create hidden state with query + empty trace |
| 3. Loop | Call LLM with shared reasoning prompt + current state |
| 4. Check | Evaluate halt conditions after each iteration |
| 5. Return | Present final answer + condensed trace + loop stats |

### Halt Conditions

| Trigger | Condition | Paper Analog |
|---|---|---|
| **Convergence** | `stable=true` for 2 consecutive iterations | Answer converged |
| **Confidence decay** | Confidence drops for 2 consecutive iterations | Logit margin peaked |
| **Overthinking** | `divergence_risk > 0.7` | Hidden state degradation |
| **Max depth** | Iteration == `max_depth` | Training depth ceiling |

### The Reasoning Layer

Every iteration uses the **same** prompt template. The only variables are the iteration number and the hidden state content. This is the "shared weights" inductive bias:

```
You are a recurrent reasoning layer. This is iteration {n}/{N}.

Perform exactly ONE logical hop. Advance reasoning by one compositional step.
Do NOT solve the entire problem. Do NOT critique previous steps.
Build directly upon the previous state.
```

## File Structure

```
thought-acceleration/
├── SKILL.md                      # Core skill definition
├── references/
│   ├── examples.md               # In-context curriculum (1-hop → 3-hop)
│   └── loop_theory.md            # Research background
└── scripts/
    └── divergence_check.py       # Optional deterministic validator
```

## Research Background

This skill is a procedural emulation of recurrent-depth transformers, not an architectural replication. It produces the same behavioral signature:

- **Compositional generalization** — handling multi-hop questions by unrolling reasoning steps
- **Variable compute depth** — more iterations for harder problems
- **Overthinking guardrails** — detecting when additional loops degrade rather than improve

For the full theory, see `references/loop_theory.md`.

## Optional: Divergence Checker

The included `divergence_check.py` script provides a deterministic second opinion on whether the model is overthinking. It checks for:

- Negation flips ("is" → "is not")
- Entity drift (low overlap between iterations)
- Excessive hedging
- Circular reasoning (restating without advancing)

Register it in Hermes's tool registry, or rely on the model's self-reported `divergence_risk` if unavailable.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT
