#!/usr/bin/env bash
set -euo pipefail

# install.sh - sets up a Python venv, installs dependencies, creates .env, and optionally runs the trainer
REPO_ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$REPO_ROOT"

echo "[install.sh] Setting up ATC Practice Trainer in $REPO_ROOT"

if [ ! -d "venv" ]; then
  echo "Creating virtual environment in ./venv..."
  python3 -m venv venv
else
  echo "Virtual environment already exists at ./venv"
fi

echo "Activating virtual environment and installing dependencies..."
# shellcheck disable=SC1091
. venv/bin/activate
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt

# Offer to install portaudio if Homebrew is available and PyAudio might be needed
if command -v brew >/dev/null 2>&1; then
  if grep -qi "pyaudio" requirements.txt 2>/dev/null || ! python3 -c "import pyaudio" >/dev/null 2>&1; then
    read -r -p "Homebrew detected. Would you like to attempt installing portaudio (required by PyAudio) now? [y/N]: " install_pa
    if [[ "$install_pa" =~ ^[Yy]$ ]]; then
      echo "Installing portaudio via Homebrew..."
      brew install portaudio || true
      echo "Attempting to (re)install PyAudio in the venv..."
      python3 -m pip install pyaudio || true
    fi
  fi
fi

# Create .env from .env.example or prompt the user
if [ -f ".env" ]; then
  echo ".env already exists — skipping creation. Edit it to add your OPENAI_API_KEY if needed."
else
  if [ -f ".env.example" ]; then
    cp .env.example .env
    echo "Created .env from .env.example. Please edit .env to set OPENAI_API_KEY."
  else
    cat > .env <<EOF
OPENAI_API_KEY=your_api_key_here
EOF
    echo "Created .env placeholder. Please edit .env to set OPENAI_API_KEY."
  fi
fi

echo "\nSetup complete. Next steps:\n  1) Activate the virtualenv: source venv/bin/activate\n  2) Run the trainer: python3 app/main.py\n"

read -r -p "Run the trainer now? [y/N]: " run_now
if [[ "$run_now" =~ ^[Yy]$ ]]; then
  python3 app/main.py
fi

echo "install.sh finished."
