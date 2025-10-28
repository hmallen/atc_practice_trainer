import os
import sys

from dotenv import load_dotenv
from openai import OpenAI
import yaml

# explicitly load from project root, regardless of working directory
load_dotenv(dotenv_path=os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env"))

project_root = os.path.dirname(os.path.dirname(__file__))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from prompts.loader import load_prompt
from audio.tts import speak
from audio.stt import listen
from scoring.analyzer import evaluate

print("✅ ATC Practice Trainer starting...")

prompt_path = os.path.join(os.path.dirname(__file__), "prompts", "atc_base_prompt.txt")
base_prompt = load_prompt(prompt_path)

# Load configuration
cfg_path = os.path.join(os.path.dirname(__file__), "config.yaml")
cfg = {}
if os.path.exists(cfg_path):
    try:
        with open(cfg_path, "r", encoding="utf-8") as f:
            cfg = yaml.safe_load(f) or {}
    except Exception as e:
        print(f"[Config] Failed to load config.yaml: {e}")

# Defaults
modes = cfg.get("modes", {}) if isinstance(cfg.get("modes", {}), dict) else {}
use_scoring = bool(modes.get("scoring", True))
use_voice_recognition = bool(modes.get("voice_recognition", True))
ai_voice = str(modes.get("ai_voice", "ATC_FEMALE_1"))

# Map config voices to OpenAI voices
voice_map = {
    "ATC_FEMALE_1": "alloy",
    "ATC_MALE_1": "verse",
}
tts_voice = voice_map.get(ai_voice, "alloy")

# Choose STT provider
stt_provider = str(modes.get("stt_provider", "openai_ptt"))  # options: "openai_ptt", "sr"

client = OpenAI()  # Uses your OPENAI_API_KEY

def run_session():
    print("Starting ATC Practice Trainer…\n")

    while True:
        if use_voice_recognition:
            user_input = listen(provider=stt_provider)
        else:
            try:
                user_input = input("You (type): ")
            except EOFError:
                user_input = ""

        if not user_input:
            # No audio captured or empty input; prompt again
            continue
        if "terminate" in user_input.lower():
            print("Session ended.")
            break

        print("🧠 Bozeman Tower thinking...")
        try:
            completion = client.chat.completions.create(
                model="gpt-5-nano",
                messages=[
                    {"role": "system", "content": base_prompt},
                    {"role": "user", "content": user_input},
                ]
            )
            response = completion.choices[0].message.content.strip()
        except Exception as e:
            print(f"[LLM ERROR] {e}")
            response = ""

        print(f"ATC: {response}")
        if response:
            speak(response, voice=tts_voice)

        # Scoring
        if use_scoring:
            result = evaluate(user_input, response, use_rules=True)
            score_msg = (
                f"[Score] similarity={result.get('similarity')} "
                f"rules={result.get('rules', 'n/a')} — {result.get('feedback')}"
            )
            print(score_msg)

if __name__ == "__main__":
    try:
        run_session()
    except KeyboardInterrupt:
        print("\n👋 Exiting.")
        sys.exit(0)


