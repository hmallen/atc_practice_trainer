## ATC Practice Trainer

A lightweight trainer for practicing Air Traffic Control (ATC) communications using local audio I/O and AI-driven responses.

This repository contains the app logic, audio helpers, scenario prompts, and a small scoring engine to help students rehearse ATC phraseology and procedures.

## Quick start (macOS)

Recommended: run the included installer which sets up a Python virtual environment and installs dependencies.

1. Make the installer executable and run it:

```bash
./install.sh
```

1. When the installer finishes, activate the virtual environment (if it isn't active):

```bash
source venv/bin/activate
```

1. Run the trainer:

```bash
python3 app/main.py
```

The app will prompt for voice input and respond with audio and printed text.

## Quick start (Windows)

1. Ensure Python 3.10+ is installed and on PATH.
1. Create and activate a virtual environment:

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

1. Install dependencies:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Note: PyAudio may require PortAudio binaries on Windows. If install fails, consider using the `sr` STT provider in config (no PyAudio), or install prebuilt wheels for PyAudio.

1. Run the trainer:

```powershell
python app\main.py
```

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

On Windows (PowerShell):

```powershell
Copy-Item .env.example .env
```

## Configuration

- `app/config.yaml` — main runtime options (modes, toggles, voice selections).
- `prompts/` — base prompt templates used to drive the AI behaviors.
- `app/scenarios/` — JSON scenario definitions used by the trainer.
- `audio/` — helpers for STT/TTS: `stt.py`, `tts.py`.
- `scoring/` — analysis and rules (if present) for grading student responses.
- Default base prompt file: `atc_base_prompt.txt` (repo root). Additional prompt examples in `app/prompts/`.

Key options in `app/config.yaml` (under `modes:`):

- `voice_recognition`: true/false to enable microphone STT. If false, you can type inputs.
- `stt_provider`: `openai_ptt` (push-to-talk, requires PyAudio/keyboard/pygame) or `sr` (SpeechRecognition + Google API).
- `ai_voice`: maps to OpenAI TTS voice: `ATC_FEMALE_1` → `alloy`, `ATC_MALE_1` → `verse`.

## Usage

- Hold SPACE to talk when `modes.stt_provider` is `openai_ptt` (push-to-talk).
- To type instead of speaking, set `modes.voice_recognition: false`.
- Change AI voice by editing `modes.ai_voice`.
- Alternatively, run as a module: `python -m app.main`

## Model

- Chat model in `app/main.py` defaults to `gpt-5-mini`. If unavailable in your account/region, change to a supported model (for example `gpt-4o-mini`).
- TTS model in `audio/tts.py` defaults to `gpt-4o-mini-tts`.
- STT (OpenAI provider) in `audio/stt.py` defaults to `gpt-4o-mini-transcribe`.

## Scoring

- The trainer reports a similarity score between your transmission and the expected one.
- If `scoring/rules.json` is present, additional rule-based points may be included.
- You can customize rules by editing `scoring/rules.json` (keywords and simple penalties).

## Troubleshooting

- If you get build errors installing audio packages (for example `pyaudio`), install PortAudio first:

```bash
# macOS (Homebrew required)
brew install portaudio
python3 -m pip install pyaudio
```

- Windows: If PyAudio install fails, try prebuilt wheels via pipwin:

```powershell
python -m pip install pipwin
pipwin install pyaudio
```

- If the app can't access your microphone or speakers, verify macOS privacy settings (System Settings → Privacy & Security → Microphone).

- Windows microphone privacy: Settings → Privacy & security → Microphone → Allow desktop apps to access your microphone.

- Windows PTT hotkey: the `keyboard` library may require running PowerShell/terminal as Administrator. If PTT doesn’t work, either run elevated or set `modes.stt_provider: "sr"` to avoid PTT.

- If you see missing-file errors for scoring or scenarios, confirm the `app/scenarios/` and `scoring/` folders exist and contain the expected JSON/Python files.

## Developer notes

- Code entrypoint: `app/main.py`.
- Add or edit scenario definitions in `app/scenarios/` to create new practice exercises (optional; not consumed by the main loop yet).
- Keep prompts in `prompts/` concise and use the provided templates for consistent AI behavior.

## Testing and linting

- Run tests: `pytest -q`
- Lint: `ruff check .`

## Contributing

PRs welcome. Please keep changes focused and add tests for any scoring or parsing logic.

## License

See repository LICENSE (if present) or add one appropriate for your project.
