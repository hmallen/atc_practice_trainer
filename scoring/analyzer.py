# scoring/analyzer.py

from difflib import SequenceMatcher

def evaluate(student_transmission: str, expected_transmission: str) -> dict:
    """
    Compare student's spoken text with the ideal ATC phrase and return a similarity score.
    """
    ratio = SequenceMatcher(None, student_transmission.lower(), expected_transmission.lower()).ratio()
    score = round(ratio * 100, 1)
    feedback = "Excellent phraseology!" if score > 90 else \
                "Good job, but review standard phraseology." if score > 70 else \
                "Needs work — missing or incorrect call elements."

    return {
        "similarity": score,
        "feedback": feedback
    }

