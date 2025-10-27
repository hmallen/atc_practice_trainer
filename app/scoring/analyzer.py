import json
rules = json.load(open("app/scoring/rules.json"))

def evaluate(pilot, atc):
    score = 0
    for category, keywords in rules["keywords"].items():
        if any(k in pilot.lower() for k in keywords):
            score += 2
    if "ridgeline" not in pilot.lower():
        score += rules["penalties"]["missing_call_sign"]
    print(f"Score: {score}")
