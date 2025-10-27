from dotenv import load_dotenv
import os

# explicitly load from project root, regardless of working directory
load_dotenv(dotenv_path=os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env"))

import openai
from prompts.loader import load_prompt
from audio.tts import speak
from audio.stt import listen
from scoring.analyzer import evaluate
from dotenv import load_dotenv
load_dotenv()


print("✅ ATC Practice Trainer starting...")

base_prompt = load_prompt("atc_base_prompt.txt")

from openai import OpenAI
client = OpenAI()  # Uses your OPENAI_API_KEY

def run_session():
    print("Starting ATC Practice Trainer…\n")
    base_prompt = load_prompt("atc_base_prompt.txt")

    while True:
        user_input = listen()
        if "terminate" in user_input.lower():
            print("Session ended.")
            break

        print("🧠 Bozeman Tower thinking...")
        completion = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": base_prompt},
                {"role": "user", "content": user_input},
            ]
        )

        response = completion.choices[0].message.content.strip()
        print(f"ATC: {response}")
        speak(response)
        evaluate(user_input, response)

if __name__ == "__main__":
    run_session()

