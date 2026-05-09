# Reasoning Curriculum: In-Context Examples

These examples show what proper 1-hop, 2-hop, and 3-hop reasoning looks like using the Thought Acceleration format. The skill loads these to guide the model's behavior.

## Example 1: 1-Hop (Direct Link)

**Query:** "If Alice is Bob's mother, what is Alice to Bob?"

**Iteration 1:**
```yaml
reasoning_step: "Alice is explicitly stated as Bob's mother. This is a direct parent-child relationship with no intermediate links."
intermediate_conclusion: "Alice is Bob's mother."
confidence: 0.99
stable: true
divergence_risk: 0.0
```

**Halt:** Stability triggered (stable=true on first iteration).
**Final Answer:** Alice is Bob's mother.

---

## Example 2: 2-Hop (One Composition)

**Query:** "Alice is Bob's mother. Bob is Carol's father. What is Alice to Carol?"

**Iteration 1:**
```yaml
reasoning_step: "Establish the first link: Alice → Bob. Alice is Bob's mother, making Alice the grandmother of Bob's children."
intermediate_conclusion: "Alice is the grandmother of Bob's children (if any)."
confidence: 0.95
stable: false
divergence_risk: 0.1
```

**Iteration 2:**
```yaml
reasoning_step: "Establish the second link: Bob → Carol. Bob is Carol's father. Therefore, Carol is Bob's child. Combining with iteration 1: Alice is Bob's mother, and Carol is Bob's child, so Alice is Carol's grandmother."
intermediate_conclusion: "Alice is Carol's grandmother."
confidence: 0.97
stable: true
divergence_risk: 0.0
```

**Halt:** Stability triggered (stable=true for 2 consecutive iterations).
**Final Answer:** Alice is Carol's grandmother.

---

## Example 3: 3-Hop (Multi-Hop Generalization)

**Query:** "Alice is Bob's mother. Bob is Carol's father. Carol is Dan's mother. Who is Dan's great-grandmother?"

**Iteration 1:**
```yaml
reasoning_step: "Decompose into atomic facts. Fact 1: Alice is Bob's mother. Fact 2: Bob is Carol's father. Fact 3: Carol is Dan's mother."
intermediate_conclusion: "Three atomic facts established. No composition yet."
confidence: 0.90
stable: false
divergence_risk: 0.0
```

**Iteration 2:**
```yaml
reasoning_step: "First composition: Alice → Bob → Carol. From Example 2 pattern: Alice is Carol's grandmother."
intermediate_conclusion: "Alice is Carol's grandmother."
confidence: 0.92
stable: false
divergence_risk: 0.1
```

**Iteration 3:**
```yaml
reasoning_step: "Second composition: Alice → Carol → Dan. Alice is Carol's grandmother. Carol is Dan's mother. Therefore, Alice is Dan's great-grandmother (grandmother of Dan's mother)."
intermediate_conclusion: "Alice is Dan's great-grandmother."
confidence: 0.95
stable: true
divergence_risk: 0.0
```

**Iteration 4:**
```yaml
reasoning_step: "Verify: Alice (great-grandmother) → Bob (grandfather) → Carol (mother) → Dan (child). The chain holds."
intermediate_conclusion: "Alice is Dan's great-grandmother."
confidence: 0.96
stable: true
divergence_risk: 0.0
```

**Halt:** Stability triggered (stable=true for 2 consecutive iterations).
**Final Answer:** Alice is Dan's great-grandmother.

---

## Example 4: Overthinking Detection

**Query:** "What is 2 + 2?"

**Iteration 1:**
```yaml
reasoning_step: "Basic arithmetic: 2 + 2 = 4."
intermediate_conclusion: "4"
confidence: 1.0
stable: true
divergence_risk: 0.0
```

**Iteration 2 (hypothetical if loop continued):**
```yaml
reasoning_step: "Wait, in modular arithmetic with base 3, 2 + 2 = 1 (since 4 mod 3 = 1). But the query did not specify modular arithmetic. However, in some contexts..."
intermediate_conclusion: "4 (but considering edge cases)"
confidence: 0.70
stable: false
divergence_risk: 0.8
```

**Halt:** Divergence triggered (divergence_risk > 0.7).
**Final Answer:** 4 (from iteration 1, before overthinking began).

---

## Key Patterns to Emulate

1. **One hop per iteration:** Each pass adds exactly one new inference. No more, no less.
2. **Build, don't critique:** Each step extends the previous state. No self-correction inside the loop.
3. **Specificity:** Name exact entities, variables, and links. Avoid vague language like "connects to" or "relates to."
4. **Confidence calibration:** High confidence for direct facts, moderate for compositions, lower for uncertain leaps.
5. **Stable convergence:** The answer should stabilize before halting, not oscillate.
