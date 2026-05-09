#!/usr/bin/env python3
"""
divergence_check.py

OPTIONAL helper for Thought Acceleration skill.
Provides deterministic divergence scoring as a second opinion to the model's
self-reported divergence_risk. If unavailable, the skill falls back to the
model's own assessment.

Can be registered in Hermes Agent's tool registry for automatic invocation.
"""

import argparse
import json
import re
import json
import re

def calculate_divergence(prev_conclusion, curr_conclusion, reasoning_step):
    """
    Calculate divergence risk between two reasoning steps.
    Returns a float between 0.0 and 1.0.
    """
    risk = 0.0
    reasons = []

    # 1. Contradiction check: negation words flipped
    negation_pairs = [("is", "is not"), ("are", "are not"), ("will", "will not"),
                      ("can", "cannot"), ("does", "does not"), ("has", "has not")]

    prev_lower = prev_conclusion.lower() if prev_conclusion else ""
    curr_lower = curr_conclusion.lower() if curr_conclusion else ""

    for pos, neg in negation_pairs:
        if pos in prev_lower and neg in curr_lower:
            risk += 0.4
            reasons.append(f"Negation flip detected: '{pos}' -> '{neg}'")
            break
        if neg in prev_lower and pos in curr_lower:
            risk += 0.4
            reasons.append(f"Negation flip detected: '{neg}' -> '{pos}'")
            break

    # 2. Topic drift: check if key entities from previous conclusion are missing
    if prev_conclusion:
        # Extract capitalized words and quoted terms as entities
        prev_entities = set(re.findall(r'[A-Z][a-zA-Z]+', prev_conclusion))
        curr_entities = set(re.findall(r'[A-Z][a-zA-Z]+', curr_conclusion))

        if prev_entities:
            overlap = len(prev_entities & curr_entities) / len(prev_entities)
            if overlap < 0.5:
                risk += 0.3
                reasons.append(f"Entity overlap low: {overlap:.1%}")

    # 3. Overcomplication: excessive hedging or qualification
    hedge_words = ["however", "but", "although", "conversely", "alternatively", 
                   "on the other hand", "that said", "nevertheless"]

    step_lower = reasoning_step.lower()
    hedge_count = sum(1 for word in hedge_words if word in step_lower)
    if hedge_count >= 2:
        risk += 0.2
        reasons.append(f"Excessive hedging ({hedge_count} instances)")

    # 4. Circular reasoning: restating without advancing
    if prev_conclusion and curr_conclusion:
        # Simple similarity check
        prev_words = set(prev_lower.split())
        curr_words = set(curr_lower.split())
        if prev_words and curr_words:
            jaccard = len(prev_words & curr_words) / len(prev_words | curr_words)
            if jaccard > 0.85 and len(curr_lower) > len(prev_lower) * 1.2:
                risk += 0.15
                reasons.append("Circular expansion: restating with more words but no new info")

    # Cap at 1.0
    risk = min(1.0, risk)

    return {
        "divergence_risk": round(risk, 2),
        "threshold": 0.7,
        "triggers_halt": risk > 0.7,
        "reasons": reasons if reasons else ["No divergence signals detected"]
    }

def main():
    parser = argparse.ArgumentParser(description="Check for reasoning divergence")
    parser.add_argument("--prev", required=True, help="Previous iteration conclusion")
    parser.add_argument("--curr", required=True, help="Current iteration conclusion")
    parser.add_argument("--step", required=True, help="Current reasoning step text")

    args = parser.parse_args()

    result = calculate_divergence(args.prev, args.curr, args.step)
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
