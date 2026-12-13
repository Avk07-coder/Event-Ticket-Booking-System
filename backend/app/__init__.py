from pathlib import Path

from dotenv import load_dotenv

# Load backend/.env before any module reads its settings. Real environment variables win.
load_dotenv(Path(__file__).resolve().parents[1] / ".env")
