# Recurrent-Depth Transformers: Theory Reference

This document explains the research behind the Thought Acceleration skill. Load this when the user asks for the theoretical basis.

## The Problem: Fixed Thinking Budget

Standard transformers have a fixed number of layers. Every question — easy or hard — gets exactly that many layers of computation. A 4-layer model processes "What is 2+2?" and "Prove Fermat's Last Theorem" with the same 4 layers. There is no way to "think longer" on demand.

## The Solution: Recurrent Depth

Instead of stacking L different layers, use one layer block and apply it R times (recurrent iterations). The same parameters process the hidden state repeatedly:

h^(r+1) = f_θ(h^(r))

Where:
- h^(r) is the hidden state at iteration r
- f_θ is the transformer block with shared weights θ
- R is the recurrence depth (variable at inference time)

## Key Research Findings

### 1. Systematic Generalization via Grokking

Recurrent-depth transformers exhibit a three-phase training dynamic:

- **Phase 1 (Memorization):** The model parrots back seen examples. OOD accuracy ≈ 0%.
- **Phase 2 (In-Distribution Generalization):** The model handles new combinations of seen patterns, but only for lengths it trained on.
- **Phase 3 (Systematic Generalization):** The model "clicks" and can compose never-seen combinations. OOD accuracy jumps sharply.

This phase transition is visible in internal activations (logit lens analysis).

### 2. Depth Extrapolation

A model trained on up to k-hop reasoning can generalize to k+1, k+2, etc. by simply increasing R at inference time. More loops = deeper reasoning, without retraining.

### 3. Overthinking

Excessive recurrence degrades performance. There is an optimal R for each task complexity. Beyond that:
- Logit margins decline
- The model second-guesses correct answers
- Hidden state degradation occurs

The sweet spot is typically R slightly above the training depth.

### 4. Dynamic Recurrence

Training with variable R (sampling from a distribution) outperforms fixed R. This encourages the model to be robust across different reasoning depths.

## Why This Matters for a Skill File

A skill file cannot perform gradient descent or weight sharing. But it CAN mimic the inference-time behavior:
- Same prompt applied iteratively (analogous to shared weights)
- Serialized state passed between iterations (analogous to hidden state)
- Variable depth at inference (analogous to scaling R)
- Adaptive halting (analogous to detecting overthinking)

The skill is a procedural emulation, not an architectural replication. It produces the same behavioral signature: compositional depth, convergence detection, and overthinking guardrails.

## Citations

- Loop, Think and Generalize: Implicit Reasoning in Recurrent Depth Transformers (OSU NLP Group)
- Grokked Transformers: Implicit Reasoning Beyond Patterns (related work on grokking)
