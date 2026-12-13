from datetime import datetime, timedelta
from conftest import register_and_login, create_admin

def event_payload(code="EVT-001", seats=10):
    return {"event_code":code,"name":"Python Live Concert","venue":"Pune Arena","category":"concert","description":"A live event","starts_at":(datetime.utcnow()+timedelta(days=10)).isoformat(),"ticket_price":500,"seats_available":seats}

def test_register_login_and_duplicate_email(client):
    response = client.post("/api/auth/register", json={"name":"A Customer","email":"a@example.com","password":"Password123"})
    assert response.status_code == 201
    assert client.post("/api/auth/register", json={"name":"A Customer","email":"a@example.com","password":"Password123"}).status_code == 409
    assert client.post("/api/auth/login", json={"email":"a@example.com","password":"Password123"}).status_code == 200

def test_admin_only_event_creation_and_unique_code(client):
    assert client.post("/api/events", json=event_payload()).status_code == 401
    admin = create_admin(client)
    assert client.post("/api/events", json=event_payload(), headers=admin).status_code == 201
    assert client.post("/api/events", json=event_payload(), headers=admin).status_code == 409

def test_booking_reduces_seats_and_cancellation_restores(client):
    admin = create_admin(client)
    event = client.post("/api/events", json=event_payload(), headers=admin).json()
    customer = register_and_login(client)
    booking = client.post(f"/api/events/{event['id']}/book", json={"tickets":3}, headers=customer)
    assert booking.status_code == 201
    assert booking.json()["total_price"] == 1500
    assert client.get("/api/events", headers=customer).json()[0]["seats_available"] == 7
    cancelled = client.post(f"/api/bookings/{booking.json()['id']}/cancel", headers=customer)
    assert cancelled.status_code == 200 and cancelled.json()["status"] == "cancelled"
    assert client.get("/api/events", headers=customer).json()[0]["seats_available"] == 10
    assert client.post(f"/api/bookings/{booking.json()['id']}/cancel", headers=customer).status_code == 409

def test_invalid_ticket_count_does_not_change_inventory(client):
    admin = create_admin(client)
    event = client.post("/api/events", json=event_payload(seats=2), headers=admin).json()
    customer = register_and_login(client)
    assert client.post(f"/api/events/{event['id']}/book", json={"tickets":3}, headers=customer).status_code == 400
    assert client.get("/api/events", headers=customer).json()[0]["seats_available"] == 2

def test_user_cannot_cancel_another_users_booking(client):
    admin = create_admin(client)
    event = client.post("/api/events", json=event_payload(), headers=admin).json()
    first = register_and_login(client, "first@example.com")
    second = register_and_login(client, "second@example.com")
    booking = client.post(f"/api/events/{event['id']}/book", json={"tickets":1}, headers=first).json()
    assert client.post(f"/api/bookings/{booking['id']}/cancel", headers=second).status_code == 403

def test_event_search_filters(client):
    admin = create_admin(client)
    client.post("/api/events", json=event_payload(), headers=admin)
    customer = register_and_login(client)
    assert len(client.get("/api/events/search?category=concert&min_price=400", headers=customer).json()) == 1
    assert len(client.get("/api/events/search?category=theatre", headers=customer).json()) == 0

def test_cannot_book_event_that_has_started(client):
    admin = create_admin(client)
    payload = event_payload()
    payload["starts_at"] = (datetime.utcnow() - timedelta(hours=1)).isoformat()
    event = client.post("/api/events", json=payload, headers=admin).json()
    customer = register_and_login(client)
    response = client.post(f"/api/events/{event['id']}/book", json={"tickets":1}, headers=customer)
    assert response.status_code == 400
    assert "already started" in response.json()["detail"]
