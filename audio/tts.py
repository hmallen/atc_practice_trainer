# audio/tts.py
import os
import tempfile
import warnings
warnings.filterwarnings(
    "ignore",
    message=r"pkg_resources is deprecated as an API.*",
    category=UserWarning,
)
import pygame
from openai import OpenAI

client = OpenAI()

def speak(text: str, voice: str = "alloy"):
    """
    Generate realistic ATC-style speech using OpenAI TTS.
    Voice options: 'alloy', 'verse', 'cobalt', 'sage' (try each for tone).
    """
    if not text or not text.strip():
        return

    print("🎧 Generating ATC voice...")

    try:
        # Create a temporary MP3 file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp:
            speech_path = tmp.name
            with client.audio.speech.with_streaming_response.create(
                model="gpt-4o-mini-tts",
                voice=voice,  # “alloy” sounds calm, “verse” sounds more masculine
                input=text
            ) as response:
                response.stream_to_file(speech_path)

        # Play the MP3 through pygame mixer
        pygame.mixer.init()
        pygame.mixer.music.load(speech_path)
        pygame.mixer.music.play()

        # Wait until done playing
        while pygame.mixer.music.get_busy():
            pygame.time.wait(100)

        pygame.mixer.quit()
        os.remove(speech_path)

    except Exception as e:
        print(f"[TTS ERROR] {e}")

