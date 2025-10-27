from pathlib import Path

def load_prompt(filename: str | None = None) -> str:
    """
    Load the base ATC prompt text.  If a filename is provided and found,
    the contents of that file are returned; otherwise a default prompt is used.
    """
    if filename:
        path = Path(filename)
        if path.exists():
            return path.read_text(encoding="utf-8").strip()
        else:
            print(f"[Warning] prompt file '{filename}' not found – using default prompt.")
    return (
        "You are Bozeman Tower. Respond to Ridgeline 33 using realistic FAA phraseology "
        "based on AIM 4-2. Keep transmissions concise and professional."
    )
