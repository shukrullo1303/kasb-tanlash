from typing import Any, Dict


def score_assessment(answers: Dict[str, Any], scoring_rules: Dict[str, Any]) -> Dict[str, float]:
    """
    answers: {"q1": 2, "q2": 5, ...}
    scoring_rules: {
      "scales": {
        "HUMAN": {"items": {"q1": +1, "q5": -1}, "range": [0, 20]},
        "INFO":  {"items": {"q2": +1, "q7": +1}}
      }
    }
    """
    out: Dict[str, float] = {}
    scales = scoring_rules.get("scales", {})
    for scale, rule in scales.items():
        total = 0.0
        for qid, weight in rule.get("items", {}).items():
            val = answers.get(qid, 0)
            try:
                v = float(val)
            except (ValueError, TypeError):
                v = 0.0
            total += v * float(weight)
        out[scale] = total
    return out

