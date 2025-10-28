from scoring.analyzer import evaluate


def test_evaluate_similarity_only():
    res = evaluate("Ridgeline 33 ready for departure runway 12", "Cleared for takeoff runway 12")
    assert isinstance(res, dict)
    assert "similarity" in res
    assert isinstance(res["similarity"], (int, float))


def test_evaluate_with_rules():
    res = evaluate(
        "Ridgeline 33 taxi to runway 12 via alpha",
        "Taxi to runway 12 via alpha",
        use_rules=True,
    )
    assert isinstance(res, dict)
    assert "similarity" in res
    assert "rules" in res  # rules.json present, rules score should be included
