---
name: thought-acceleration
description: Activate when the user asks questions requiring multi-step reasoning, causal inference, logical deduction, connecting facts across domains, or synthesizing disconnected information. Use for multi-hop questions, root-cause debugging, strategic analysis, mathematical proofs, chain-of-thought reasoning, or any task where the user says "think deeper," "reason through this," or "walk me through the logic." Also trigger when the user seems stuck on a complex problem and a single-pass answer would be superficial. Make sure to use this skill whenever reasoning depth matters, even if the user does not explicitly ask for "step by step" reasoning.
---

# Thought Acceleration

A recurrent-depth reasoning skill for Hermes Agent. Mimics the behavior of looped transformers by applying the same reasoning layer iteratively, passing serialized state between passes, with adaptive halting to prevent overthinking.

## Why This Exists

Standard transformer-based AI has a fixed amount of thinking per question — like a recipe with a fixed number of steps. A simple question uses all steps; a hard question is still capped at the same number. This skill removes that ceiling by letting the model loop through the same reasoning station multiple times, building compositional depth on demand.

This is inspired by recurrent-depth transformers (Loop, Think and Generalize), where the same layer weights are applied iteratively to enable multi-hop generalization. The skill translates that architecture into a prompt-based workflow.

## When to Use

- Multi-hop questions ("Alice is Bob's mom, Bob is Carol's dad, who is Dan's great-grandmother?")
- Root-cause analysis ("Why did the deployment fail? Trace through the chain.")
- Mathematical proofs or derivations
- Strategic planning with interdependent variables
- Debugging complex systems with cascading failures
- Synthesizing information from disconnected sources
- Any time the user asks for deeper reasoning or iterative analysis

## When NOT to Use

- Simple lookups or single-fact retrieval
- Creative writing where flow matters more than logic
- Tasks better handled by a GAN evaluator loop (quality assurance, style polishing)
- Real-time tasks where latency is critical (each loop adds API latency)

## Core Workflow

### Step 1: Assess Query Complexity

Estimate the required reasoning depth before starting the loop:

| Complexity | Description | Initial N |
|---|---|---|
| Low | Direct lookup, single causal link | 2 |
| Medium | Two connected inferences, standard debugging | 3-4 |
| High | Three+ hops, strategic synthesis, novel proof | 5-6 |

Set `max_depth` based on this estimate. The user can override by saying "think N steps" or "go deeper."

### Step 2: Initialize Hidden State

Create the initial hidden state for iteration 1:

```yaml
iteration: 1
max_depth: <estimated N>
query: <original user query>
previous_conclusion: null
reasoning_trace: []
```

### Step 3: Run the Recurrent Loop

For each iteration from 1 to max_depth:

1. **Call the LLM** with the reasoning layer prompt (see below) + current hidden state
2. **Receive structured output** (YAML format)
3. **Update hidden state** in Hermes memory
4. **Check halt conditions** — if any trigger, break and return the best answer
5. **If not halted**, feed the updated state into the next iteration

Each iteration is a real API call. The same reasoning prompt is used every time. The only variables are the iteration number and the hidden state content.

### Step 4: Return Final Answer

When the loop halts, present:
- The final conclusion
- A condensed reasoning trace (summarize the hops, do not dump raw YAML)
- The halt reason (converged, confidence decay, divergence detected, or max depth reached)

## The Reasoning Layer Prompt

This is the single shared prompt applied at every iteration. It is the "same weights" of the recurrent architecture.

```
You are a recurrent reasoning layer. This is iteration {n}/{N}.

ORIGINAL QUERY:
{query}

PREVIOUS HIDDEN STATE:
{hidden_state}

TASK:
Perform exactly ONE logical hop. Advance the reasoning by one compositional step.
- Do NOT solve the entire problem in this pass.
- Do NOT critique, evaluate, or second-guess previous steps.
- Build directly upon the previous state. Add one new inference, connection, or deduction.
- If iteration 1, decompose the query into atomic facts and establish the first link.
- Be specific. Name the exact entity, variable, or causal link you are connecting.

OUTPUT FORMAT — produce ONLY this YAML block, nothing else:

```yaml
reasoning_step: "The single new inference made in this iteration"
intermediate_conclusion: "The current best partial answer after this hop"
confidence: 0.0-1.0
stable: true_or_false
divergence_risk: 0.0-1.0
```

FIELD RULES:
- reasoning_step: exactly ONE hop. Reference specific entities. No critique.
- intermediate_conclusion: complete sentence, derivable from all steps so far.
- confidence: 1.0 = certain fact; 0.7-0.95 = composition; <0.7 = uncertain leap.
- stable: true ONLY if this conclusion is substantively identical to the previous iteration's conclusion. Cosmetic changes do not count.
- divergence_risk: >0.7 triggers immediate halt. Elevate if contradicting, overcomplicating, or introducing irrelevant tangents.
```

## Halt Conditions

Check after every iteration. If ANY condition triggers, halt immediately and return the best answer from the previous stable iteration.

### 1. Stability Halt (Convergence)

```
IF stable == true for 2 consecutive iterations:
    HALT
    RETURN intermediate_conclusion from the first stable iteration
```

The answer has converged. Further loops add no new information.

### 2. Confidence Decay Halt (Peak Passed)

```
IF confidence decreases for 2 consecutive iterations:
    HALT
    RETURN intermediate_conclusion from the peak-confidence iteration
```

The model has passed the sweet spot and is starting to second-guess itself. This mirrors the "logit margin peak" observed in recurrent transformers.

### 3. Divergence Halt (Overthinking)

```
IF divergence_risk > 0.7:
    HALT
    RETURN intermediate_conclusion from the previous iteration
    LOG overthinking event to memory
```

The model is spiraling — introducing contradictions or overcomplicating the reasoning. This is the "overthinking" regime from the paper.

**Optional tool:** If `scripts/divergence_check.py` is available in the tool registry, invoke it for a deterministic second opinion. Pass `--prev`, `--curr`, and `--step`. If the script is not available, rely on the model's self-reported `divergence_risk`.

### 4. Max Depth Halt (Hard Cap)

```
IF iteration == max_depth:
    HALT
    RETURN current intermediate_conclusion
```

Safety cap. Default is 6. The user can request more, but warn that excessive depth risks degradation.

## Memory Integration

Use Hermes persistent memory (SQLite with FTS5) to store:

- `thought_acceleration_state`: Current hidden state for the active reasoning session
- `thought_acceleration_trace`: Full log of all iterations (for user inspection)
- `thought_acceleration_overthinking`: Log of runs halted due to divergence (for pattern learning)

After each iteration, write the updated state to memory. After the loop completes, archive the trace.

## Quality Assurance Handoff

After Thought Acceleration returns a final answer, if the user asks for quality assurance or the answer seems high-stakes, hand off to a separate GAN evaluator skill. Feed it:
- The final answer
- The condensed reasoning trace
- The original query

Do NOT run adversarial evaluation inside the recurrent loop. The loop is for depth; the evaluator is for quality assurance.

## Output Format to User

When presenting the final answer, use this structure:

```
**Answer:** [Final conclusion]

**Reasoning Trace:**
1. [Hop 1 summary]
2. [Hop 2 summary]
3. [Hop 3 summary]
...

**Loop Stats:**
- Iterations used: N
- Halt reason: [converged / confidence_decay / divergence / max_depth]
- Peak confidence: X.X
```

Keep the reasoning trace concise. The user cares about the logic, not the raw YAML.

## Examples

See `references/examples.md` for in-context curriculum showing 1-hop, 2-hop, and 3-hop reasoning traces using this exact format.

## Theory Reference

See `references/loop_theory.md` for the research background on recurrent-depth transformers, grokking dynamics, and overthinking. Load this only if the user asks for the "why" behind the skill.
