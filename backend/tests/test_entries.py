SAMPLE = {
    "title": "Fertilizer",
    "amount": "125.50",
    "category": "Supplies",
    "occurred_on": "2026-11-01",
    "notes": "North field",
}


def test_health(client):
    assert client.get("/api/health").json() == {"status": "ok"}


def test_create_and_get_entry(client):
    created = client.post("/api/entries", json=SAMPLE)
    assert created.status_code == 201
    body = created.json()
    assert body["title"] == "Fertilizer"
    assert body["amount"] == "125.50"

    fetched = client.get(f"/api/entries/{body['id']}")
    assert fetched.status_code == 200
    assert fetched.json()["category"] == "Supplies"


def test_list_filters_by_category(client):
    client.post("/api/entries", json=SAMPLE)
    client.post("/api/entries", json={**SAMPLE, "category": "Labor", "amount": "80.00"})

    labor = client.get("/api/entries", params={"category": "Labor"}).json()
    assert [e["category"] for e in labor] == ["Labor"]


def test_update_entry(client):
    entry_id = client.post("/api/entries", json=SAMPLE).json()["id"]
    resp = client.put(f"/api/entries/{entry_id}", json={**SAMPLE, "amount": "99.99"})
    assert resp.status_code == 200
    assert resp.json()["amount"] == "99.99"


def test_delete_entry(client):
    entry_id = client.post("/api/entries", json=SAMPLE).json()["id"]
    assert client.delete(f"/api/entries/{entry_id}").status_code == 204
    assert client.get(f"/api/entries/{entry_id}").status_code == 404


def test_summary_groups_by_category(client):
    client.post("/api/entries", json=SAMPLE)
    client.post("/api/entries", json={**SAMPLE, "amount": "24.50"})
    client.post("/api/entries", json={**SAMPLE, "category": "Labor", "amount": "80.00"})

    summary = {s["category"]: s for s in client.get("/api/entries/summary").json()}
    assert summary["Supplies"]["total"] == "150.00"
    assert summary["Supplies"]["count"] == 2
    assert summary["Labor"]["count"] == 1


def test_rejects_invalid_entry(client):
    resp = client.post("/api/entries", json={**SAMPLE, "title": ""})
    assert resp.status_code == 422
