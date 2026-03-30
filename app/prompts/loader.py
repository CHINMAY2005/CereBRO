from pathlib import Path

BASE_PATH = Path(__file__).parent


def load_prompt(name: str) -> str:
    path = BASE_PATH / name
    return path.read_text(encoding="utf-8")
