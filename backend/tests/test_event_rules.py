"""Event times, categories and environment configuration."""
import shutil
import subprocess
import sys
from pathlib import Path

from conftest import create_admin


def payload(**changes):
    return {"event_code": "TZ-1", "name": "Show", "venue": "Hall", "category": "concert",
            "starts_at": "2099-02-20T18:30:00+05:30", "ticket_price": 1, "seats_available": 1, **changes}


def test_event_time_keeps_its_instant(client):
    admin = create_admin(client)
    created = client.post("/api/events", json=payload(), headers=admin).json()
    assert created["starts_at"] == "2099-02-20T13:00:00Z"
    assert client.get("/api/events", headers=admin).json()[0]["starts_at"] == "2099-02-20T13:00:00Z"


def test_search_date_range_accepts_timezones(client):
    admin = create_admin(client)
    client.post("/api/events", json=payload(), headers=admin)
    params = {"date_from": "2099-02-20T18:00:00+05:30", "date_to": "2099-02-20T19:00:00+05:30"}
    assert len(client.get("/api/events/search", params=params, headers=admin).json()) == 1


def test_unknown_category_is_rejected(client):
    admin = create_admin(client)
    assert client.post("/api/events", json=payload(category="party"), headers=admin).status_code == 422


def test_dotenv_file_is_loaded(tmp_path):
    backend = Path(__file__).parents[1]
    shutil.copytree(backend / "app", tmp_path / "app")
    (tmp_path / ".env").write_text("SECRET_KEY=from-dotenv\n")
    code = "from app.security import SECRET_KEY; print(SECRET_KEY)"
    result = subprocess.run([sys.executable, "-c", code], cwd=tmp_path, env={"SYSTEMROOT": __import__("os").environ.get("SYSTEMROOT", "")},
                            capture_output=True, text=True)
    assert result.stdout.strip() == "from-dotenv"
