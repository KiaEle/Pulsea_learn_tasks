import pytest


def test_get_plans(client):
    response = client.get("/plans")

    assert response.status_code == 200
    assert len(response.json()) == 3


def test_duplicate_phone(client):
    response = client.post("/clients", json={
        "name": "Иван",
        "phone": "+79991234567"
    })

    assert response.status_code == 201

    response = client.post("/clients", json={
        "name": "Алексей",
        "phone": "+79991234567"
    })

    assert response.status_code == 409


@pytest.mark.parametrize("name, phone", [
    ("", "+79991234567"),
    ("   ", "+79991234567"),
    ("Иван", ""),
    ("Иван", "123"),
    ("Иван", "abcdefghij"),
    ("Иван", "+7999123456789012"),
])
def test_invalid_client(client, name, phone):
    response = client.post("/clients", json={
        "name": name,
        "phone": phone
    })

    assert response.status_code == 422


@pytest.mark.parametrize("plan_id, visits_limit", [
    (1, 1),
    (2, 8),
])
def test_visit_limit(client, plan_id, visits_limit):
    response = client.post("/clients", json={
        "name": "Иван",
        "phone": "+79991234567"
    })

    assert response.status_code == 201

    client_id = response.json()["id"]

    response = client.post(f"/clients/{client_id}/memberships", json={
        "plan_id": plan_id
    })

    assert response.status_code == 201

    for i in range(visits_limit):
        response = client.post(f"/clients/{client_id}/visits")

        expected_visits = visits_limit - i - 1

        assert response.status_code == 201
        assert response.json()["remaining_visits"] == expected_visits

    response = client.post(f"/clients/{client_id}/visits")

    assert response.status_code == 400
    assert response.json()["detail"] == "Нет активного абонемента"


def test_unlimited_membership(client):
    response = client.post("/clients", json={
        "name": "Иван",
        "phone": "+79991234567"
    })

    assert response.status_code == 201

    client_id = response.json()["id"]

    response = client.post(f"/clients/{client_id}/memberships", json={
        "plan_id": 3
    })

    assert response.status_code == 201

    for _ in range(3):
        response = client.post(f"/clients/{client_id}/visits")

        assert response.status_code == 201
        assert response.json()["remaining_visits"] is None

    response = client.get(f"/clients/{client_id}/visits")

    assert response.status_code == 200
    assert len(response.json()) == 3


@pytest.mark.parametrize("first_plan, second_plan", [
    (1, 1),
    (1, 2),
    (2, 3),
    (3, 1),
    (3, 3),
])
def test_second_active_membership(client, first_plan, second_plan):
    response = client.post("/clients", json={
        "name": "Иван",
        "phone": "+79991234567"
    })

    assert response.status_code == 201

    client_id = response.json()["id"]

    response = client.post(f"/clients/{client_id}/memberships", json={
        "plan_id": first_plan
    })

    assert response.status_code == 201

    response = client.post(f"/clients/{client_id}/memberships", json={
        "plan_id": second_plan
    })

    assert response.status_code == 409


@pytest.mark.parametrize("client_exists, plan_id, error", [
    (False, 1, "Клиент не найден"),
    (True, 999, "Тариф не найден"),
])
def test_membership_not_found(client, client_exists, plan_id, error):
    client_id = 999

    if client_exists:
        response = client.post("/clients", json={
            "name": "Иван",
            "phone": "+79991234567"
        })

        assert response.status_code == 201

        client_id = response.json()["id"]

    response = client.post(f"/clients/{client_id}/memberships", json={
        "plan_id": plan_id
    })

    assert response.status_code == 404
    assert response.json()["detail"] == error

@pytest.mark.parametrize("phone, expected_status", [
    ("+79991234567", 200),
    ("+79990000000", 404),
    ("123", 422),
    ("abc", 422),
    ("", 422),
])
def test_get_client_by_phone(client, phone, expected_status):
    response = client.post("/clients", json={
        "name": "Иван",
        "phone": "+79991234567"
    })

    assert response.status_code == 201

    response = client.get("/clients", params={"phone": phone})

    assert response.status_code == expected_status

    if expected_status == 200:
        assert response.json()["name"] == "Иван"
        assert response.json()["phone"] == phone
