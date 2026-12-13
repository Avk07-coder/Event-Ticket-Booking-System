"""Admin event management and its business rules."""
from conftest import create_admin, register_and_login


def make(client, admin, code="ADM-1"):
    return client.post("/api/events", headers=admin, json={
        "event_code": code, "name": "Show", "venue": "Hall", "category": "concert",
        "starts_at": "2099-01-01T10:00:00Z", "ticket_price": 100, "seats_available": 10}).json()


def test_update_add_seats_and_delete(client):
    admin = create_admin(client)
    url = f"/api/events/{make(client, admin)['id']}"
    assert client.put(url, json={"name": "New name"}, headers=admin).json()["name"] == "New name"
    assert client.post(f"{url}/add-seats", json={"seats": 5}, headers=admin).json()["seats_available"] == 15
    assert client.delete(url, headers=admin).status_code == 204
    assert client.put(url, json={"name": "Gone"}, headers=admin).status_code == 404


def test_update_cannot_reuse_an_event_code(client):
    admin = create_admin(client)
    make(client, admin)
    other = make(client, admin, "ADM-2")
    response = client.put(f"/api/events/{other['id']}", json={"event_code": "adm-1"}, headers=admin)
    assert response.status_code == 409


def test_booked_event_is_protected(client):
    admin = create_admin(client)
    url = f"/api/events/{make(client, admin)['id']}"
    client.post(f"{url}/book", json={"tickets": 3}, headers=register_and_login(client))
    assert client.put(url, json={"seats_available": 2}, headers=admin).status_code == 400
    assert client.delete(url, headers=admin).status_code == 409


def test_search_by_name_venue_and_price(client):
    admin = create_admin(client)
    make(client, admin)
    found = client.get("/api/events/search?name=sho&venue=hal&max_price=100", headers=admin)
    assert len(found.json()) == 1
    bad = client.get("/api/events/search?min_price=2&max_price=1", headers=admin)
    assert bad.status_code == 422
