SITE = {
    "name": "Maple St Remodel",
    "client": "J. Rivera",
    "address": "114 Maple St",
}


def _add_expense(client, site_id, amount):
    return client.post(
        "/api/entries",
        json={
            "job_site_id": site_id,
            "title": "Lumber",
            "amount": amount,
            "category": "Materials",
            "occurred_on": "2026-11-01",
        },
    )


def test_create_job_site_defaults_to_active(client):
    resp = client.post("/api/job-sites", json=SITE)
    assert resp.status_code == 201
    body = resp.json()
    assert body["name"] == "Maple St Remodel"
    assert body["status"] == "active"


def test_job_site_names_are_unique(client):
    client.post("/api/job-sites", json=SITE)
    resp = client.post("/api/job-sites", json=SITE)
    assert resp.status_code == 409


def test_rejects_unknown_status(client):
    resp = client.post("/api/job-sites", json={**SITE, "status": "paused"})
    assert resp.status_code == 422


def test_list_includes_cost_totals(client):
    busy = client.post("/api/job-sites", json=SITE).json()["id"]
    client.post("/api/job-sites", json={"name": "Oak Ave Deck"})
    _add_expense(client, busy, "100.00")
    _add_expense(client, busy, "50.25")

    sites = {s["name"]: s for s in client.get("/api/job-sites").json()}
    assert sites["Maple St Remodel"]["total_cost"] == "150.25"
    assert sites["Maple St Remodel"]["entry_count"] == 2
    assert sites["Oak Ave Deck"]["total_cost"] == "0.00"
    assert sites["Oak Ave Deck"]["entry_count"] == 0


def test_list_filters_by_status(client):
    client.post("/api/job-sites", json=SITE)
    client.post("/api/job-sites", json={"name": "Old Barn", "status": "completed"})

    completed = client.get("/api/job-sites", params={"status": "completed"}).json()
    assert [s["name"] for s in completed] == ["Old Barn"]


def test_update_job_site(client):
    site_id = client.post("/api/job-sites", json=SITE).json()["id"]
    resp = client.put(f"/api/job-sites/{site_id}", json={**SITE, "status": "completed"})
    assert resp.status_code == 200
    assert resp.json()["status"] == "completed"


def test_delete_empty_job_site(client):
    site_id = client.post("/api/job-sites", json=SITE).json()["id"]
    assert client.delete(f"/api/job-sites/{site_id}").status_code == 204
    assert client.get(f"/api/job-sites/{site_id}").status_code == 404


def test_cannot_delete_job_site_with_expenses(client):
    site_id = client.post("/api/job-sites", json=SITE).json()["id"]
    _add_expense(client, site_id, "10.00")
    assert client.delete(f"/api/job-sites/{site_id}").status_code == 409
