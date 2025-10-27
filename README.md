## ATC Practice Trainer

A lightweight trainer for practicing Air Traffic Control (ATC) communications using local audio I/O and AI-driven responses.

This repository contains the app logic, audio helpers, scenario prompts, and a small scoring engine to help students rehearse ATC phraseology and procedures.

## Quick start (macOS)

Recommended: run the included installer which sets up a Python virtual environment and installs dependencies.

1. Make the installer executable and run it:

```bash
./install.sh
```

2. When the installer finishes, activate the virtual environment (if it isn't active):

```bash
source venv/bin/activate
```

3. Run the trainer:

```bash
python3 app/main.py
```

The app will prompt for voice input and respond with audio and printed text.

## Manual install

If you prefer to set things up manually:

```bash
python3 -m venv venv
source venv/bin/activate
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt
```

Create a `.env` file with your OpenAI API key (or copy from the included `.env.example`):

```bash
cp .env.example .env
# then edit .env and set OPENAI_API_KEY
```

## Configuration

- `app/config.yaml` — main runtime options (modes, toggles, voice selections).
- `prompts/` — base prompt templates used to drive the AI behaviors.
- `scenarios/` — JSON scenario definitions used by the trainer.
- `audio/` — helpers for STT/TTS: `stt.py`, `tts.py`.
- `scoring/` — analysis and rules (if present) for grading student responses.

## Troubleshooting

- If you get build errors installing audio packages (for example `pyaudio`), install PortAudio first:

```bash
# macOS (Homebrew required)
brew install portaudio
python3 -m pip install pyaudio
```

- If the app can't access your microphone or speakers, verify macOS privacy settings (System Settings → Privacy & Security → Microphone).

- If you see missing-file errors for scoring or scenarios, confirm the `scenarios/` and `scoring/` folders exist and contain the expected JSON/Python files.

## Developer notes

- Code entrypoint: `app/main.py`.
- Add or edit scenario definitions in `scenarios/` to create new practice exercises.
- Keep prompts in `prompts/` concise and use the provided templates for consistent AI behavior.

## Contributing

PRs welcome. Please keep changes focused and add tests for any scoring or parsing logic.

## License

See repository LICENSE (if present) or add one appropriate for your project.
