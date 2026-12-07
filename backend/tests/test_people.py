import pytest

WORKER = {"name": "Luis Ortega", "kind": "worker", "phone": "555-0101"}
VENDOR = {"name": "Ridge Lumber", "kind": "vendor", "company": "Ridge Lumber Co."}


@pytest.fixture()
def site_id(client):
    return client.post("/api/job-sites", json={"name": "Maple St Remodel"}).json()["id"]


def _person(client, data):
    return client.post("/api/people", json=data).json()["id"]


def _expense(client, site_id, person_id, amount):
    return client.post(
        "/api/entries",
        json={
            "job_site_id": site_id,
            "person_id": person_id,
            "title": "Framing",
            "amount": amount,
            "category": "Labor",
            "occurred_on": "2026-11-01",
        },
    )


def test_create_and_get_person(client):
    resp = client.post("/api/people", json=WORKER)
    assert resp.status_code == 201
    body = resp.json()
    assert body["kind"] == "worker"
    assert client.get(f"/api/people/{body['id']}").json()["name"] == "Luis Ortega"


def test_rejects_unknown_kind(client):
    assert client.post("/api/people", json={**WORKER, "kind": "boss"}).status_code == 422


def test_update_person(client):
    pid = _person(client, WORKER)
    resp = client.put(f"/api/people/{pid}", json={**WORKER, "phone": "555-0199"})
    assert resp.status_code == 200
    assert resp.json()["phone"] == "555-0199"


def test_list_filters_by_kind(client):
    _person(client, WORKER)
    _person(client, VENDOR)
    vendors = client.get("/api/people", params={"kind": "vendor"}).json()
    assert [p["name"] for p in vendors] == ["Ridge Lumber"]


def test_assign_person_to_site_with_role(client, site_id):
    pid = _person(client, WORKER)
    resp = client.put(
        f"/api/job-sites/{site_id}/people", json={"person_id": pid, "role": "Foreman"}
    )
    assert resp.status_code == 204

    people = client.get(f"/api/job-sites/{site_id}/people").json()
    assert [(p["person"]["name"], p["role"]) for p in people] == [("Luis Ortega", "Foreman")]

    # Assigning again updates the role instead of duplicating
    client.put(f"/api/job-sites/{site_id}/people", json={"person_id": pid, "role": "Lead"})
    people = client.get(f"/api/job-sites/{site_id}/people").json()
    assert [p["role"] for p in people] == ["Lead"]

    listed = client.get("/api/people", params={"job_site_id": site_id}).json()
    assert listed[0]["site_ids"] == [site_id]


def test_assign_unknown_person(client, site_id):
    resp = client.put(f"/api/job-sites/{site_id}/people", json={"person_id": 9999})
    assert resp.status_code == 422


def test_remove_person_from_site(client, site_id):
    pid = _person(client, WORKER)
    client.put(f"/api/job-sites/{site_id}/people", json={"person_id": pid})
    assert client.delete(f"/api/job-sites/{site_id}/people/{pid}").status_code == 204
    assert client.get(f"/api/job-sites/{site_id}/people").json() == []
    assert client.delete(f"/api/job-sites/{site_id}/people/{pid}").status_code == 404


def test_expense_linked_to_person(client, site_id):
    pid = _person(client, WORKER)
    resp = _expense(client, site_id, pid, "300.00")
    assert resp.status_code == 201
    assert resp.json()["person_id"] == pid

    only_theirs = client.get("/api/entries", params={"person_id": pid}).json()
    assert len(only_theirs) == 1


def test_expense_person_is_optional(client, site_id):
    resp = _expense(client, site_id, None, "10.00")
    assert resp.status_code == 201
    assert resp.json()["person_id"] is None


def test_expense_rejects_unknown_person(client, site_id):
    assert _expense(client, site_id, 9999, "10.00").status_code == 422


def test_totals_paid_per_person_and_per_site(client, site_id):
    other_site = client.post("/api/job-sites", json={"name": "Oak Ave Deck"}).json()["id"]
    pid = _person(client, WORKER)
    _person(client, VENDOR)
    client.put(f"/api/job-sites/{site_id}/people", json={"person_id": pid})
    _expense(client, site_id, pid, "300.00")
    _expense(client, site_id, pid, "150.50")
    _expense(client, other_site, pid, "99.50")

    people = {p["name"]: p for p in client.get("/api/people").json()}
    assert people["Luis Ortega"]["total_paid"] == "550.00"
    assert people["Luis Ortega"]["entry_count"] == 3
    assert people["Ridge Lumber"]["total_paid"] == "0.00"

    on_site = client.get(f"/api/job-sites/{site_id}/people").json()
    assert on_site[0]["total_paid"] == "450.50"
    assert on_site[0]["entry_count"] == 2


def test_cannot_delete_person_with_expenses(client, site_id):
    pid = _person(client, WORKER)
    _expense(client, site_id, pid, "10.00")
    assert client.delete(f"/api/people/{pid}").status_code == 409


def test_delete_person_removes_site_assignments(client, site_id):
    pid = _person(client, WORKER)
    client.put(f"/api/job-sites/{site_id}/people", json={"person_id": pid})
    assert client.delete(f"/api/people/{pid}").status_code == 204
    assert client.get(f"/api/job-sites/{site_id}/people").json() == []


def test_delete_site_removes_its_assignments(client, site_id):
    pid = _person(client, WORKER)
    client.put(f"/api/job-sites/{site_id}/people", json={"person_id": pid})
    assert client.delete(f"/api/job-sites/{site_id}").status_code == 204
    assert client.get("/api/people").json()[0]["site_ids"] == []
