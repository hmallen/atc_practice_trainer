# scoring/analyzer.py

from difflib import SequenceMatcher
from pathlib import Path
import json

def _load_rules() -> dict | None:
    """
    Load rules.json from this package directory if present.
    """
    rules_path = Path(__file__).with_name("rules.json")
    if rules_path.exists():
        try:
            return json.loads(rules_path.read_text(encoding="utf-8"))
        except Exception:
            return None
    return None

def _rules_score(student_transmission: str, rules: dict) -> int:
    text = student_transmission.lower()
    score = 0
    # Keyword presence
    for _category, keywords in rules.get("keywords", {}).items():
        if any(k in text for k in keywords):
            score += 2
    # Simple penalty examples
    if "ridgeline" not in text:
        score += int(rules.get("penalties", {}).get("missing_call_sign", 0))
    return score

def evaluate(
    student_transmission: str,
    expected_transmission: str,
    use_rules: bool = False,
) -> dict:
    """
    Compare student's spoken text with the ideal ATC phrase and return metrics.
    If use_rules is True and rules.json is present, include a rules-based component.
    """
    ratio = SequenceMatcher(
        None,
        student_transmission.lower(),
        expected_transmission.lower(),
    ).ratio()
    similarity = round(ratio * 100, 1)

    rules_part = None
    if use_rules:
        rules = _load_rules()
        if rules:
            rules_part = _rules_score(student_transmission, rules)

    feedback = (
        "Excellent phraseology!" if similarity > 90 else
        "Good job, but review standard phraseology." if similarity > 70 else
        "Needs work — missing or incorrect call elements."
    )

    result = {"similarity": similarity, "feedback": feedback}
    if rules_part is not None:
        result["rules"] = rules_part
    return result
