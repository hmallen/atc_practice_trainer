# audio/stt.py
import keyboard
import pyaudio
import wave
import warnings
warnings.filterwarnings(
    "ignore",
    message=r"pkg_resources is deprecated as an API.*",
    category=UserWarning,
)
import pygame
import tempfile
import os
import random
import math
from openai import OpenAI
try:
    import speech_recognition as sr  # optional provider
except Exception:
    sr = None

client = OpenAI()

def generate_noise(duration=1.0, volume=0.056):
    """Generate white noise buffer for sidetone hiss (very subtle)."""
    sample_rate = 44100
    n_samples = int(sample_rate * duration)
    buf = bytearray()
    for _ in range(n_samples):
        val = int(random.uniform(-1, 1) * 32767 * volume)
        buf += val.to_bytes(2, byteorder="little", signed=True)
    return buf

def play_beep(frequency=800, duration=0.08):
    """Play a short sine-wave beep (radio mic click)."""
    pygame.mixer.init(frequency=44100, size=-16, channels=1)
    sample_rate = 44100
    n_samples = int(sample_rate * duration)
    buf = bytearray()
    volume = 0.4
    for i in range(n_samples):
        t = int(volume * 32767 * math.sin(2 * math.pi * frequency * i / sample_rate))
        buf += t.to_bytes(2, byteorder="little", signed=True)
    snd = pygame.mixer.Sound(buffer=buf)
    snd.play()
    pygame.time.wait(int(duration * 1000))
    snd.stop()
    pygame.mixer.quit()

def play_hiss_start():
    """Start continuous sidetone hiss."""
    pygame.mixer.init(frequency=44100, size=-16, channels=1)
    hiss_buf = generate_noise(1.0, 0.056)  # 75% reduction from original 0.15
    hiss_sound = pygame.mixer.Sound(buffer=hiss_buf)
    hiss_channel = hiss_sound.play(loops=-1)
    return hiss_channel

def stop_hiss(hiss_channel):
    """Stop sidetone hiss and close mixer."""
    if hiss_channel:
        hiss_channel.stop()
    pygame.mixer.quit()

def listen_openai_ptt():
    """Push-to-talk mic capture with mic clicks and subtle sidetone hiss."""
    CHUNK = 1024
    FORMAT = pyaudio.paInt16
    CHANNELS = 1
    RATE = 44100

    audio = pyaudio.PyAudio()

    print("🎙️  Hold SPACE to talk — release to stop.")
    frames = []

    # Wait for user to press space
    try:
        keyboard.wait("space")
        print("🎤  Recording… (release SPACE to finish)")
        play_beep(1000, 0.07)  # mic click ON
        hiss = play_hiss_start()
    except KeyboardInterrupt:
        try:
            pygame.mixer.quit()
        except Exception:
            pass
        audio.terminate()
        print("\n👋 Exiting.")
        raise SystemExit(0)

    try:
        stream = audio.open(format=FORMAT, channels=CHANNELS, rate=RATE,
                            input=True, frames_per_buffer=CHUNK)

        while keyboard.is_pressed("space"):
            data = stream.read(CHUNK, exception_on_overflow=False)
            frames.append(data)

        # Stop recording
        stop_hiss(hiss)
        play_beep(700, 0.07)  # mic click OFF
        stream.stop_stream()
        stream.close()
        audio.terminate()
    except KeyboardInterrupt:
        try:
            stop_hiss(hiss)
        except Exception:
            pass
        try:
            if 'stream' in locals() and stream:
                stream.stop_stream()
                stream.close()
        except Exception:
            pass
        audio.terminate()
        print("\n👋 Exiting.")
        raise SystemExit(0)
    duration_sec = (len(frames) * CHUNK) / RATE
    if duration_sec < 0.12:
        print("⚠️  No speech detected. Press and hold SPACE while speaking.")
        return ""
    print("🎛️  Processing audio…")

    # Save to temp WAV
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as temp_wav:
        wf = wave.open(temp_wav.name, "wb")
        wf.setnchannels(CHANNELS)
        wf.setsampwidth(audio.get_sample_size(FORMAT))
        wf.setframerate(RATE)
        wf.writeframes(b"".join(frames))
        wf.close()
        temp_filename = temp_wav.name

    # Transcribe (force English language)
    try:
        with open(temp_filename, "rb") as f:
            transcript = client.audio.transcriptions.create(
                model="gpt-4o-mini-transcribe",
                file=f,
                language="en"
            )
        text = transcript.text.strip()
        print(f"🗣️  You said: {text}\n")
    except KeyboardInterrupt:
        os.remove(temp_filename)
        print("\n👋 Exiting.")
        raise SystemExit(0)
    except Exception as e:
        msg = str(e)
        if "audio duration" in msg:
            print("⚠️  Too short. Please hold SPACE a bit longer and try again.")
        else:
            print("⚠️  Could not transcribe. Please try again.")
        text = ""

    os.remove(temp_filename)
    return text


def listen_speechrec():
    """Simple STT using SpeechRecognition + Google recognizer.
    Returns empty string on failure or if SpeechRecognition not available.
    """
    if sr is None:
        return ""
    recognizer = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            print("You: ", end="", flush=True)
            audio = recognizer.listen(source)
        try:
            return recognizer.recognize_google(audio)
        except sr.UnknownValueError:
            return ""
    except Exception:
        return ""


def listen(provider: str = "openai_ptt"):
    """Provider-selecting wrapper.
    provider options: "openai_ptt" (default) or "sr" (SpeechRecognition).
    """
    if provider == "sr":
        return listen_speechrec()
    return listen_openai_ptt()

