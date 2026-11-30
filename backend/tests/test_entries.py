import pytest


@pytest.fixture()
def site_id(client):
    return client.post("/api/job-sites", json={"name": "Maple St Remodel"}).json()["id"]


@pytest.fixture()
def sample(site_id):
    return {
        "job_site_id": site_id,
        "title": "Drywall sheets",
        "amount": "125.50",
        "category": "Materials",
        "occurred_on": "2026-11-01",
        "notes": "40 sheets, 1/2 inch",
    }


def test_health(client):
    assert client.get("/api/health").json() == {"status": "ok"}


def test_create_and_get_entry(client, sample):
    created = client.post("/api/entries", json=sample)
    assert created.status_code == 201
    body = created.json()
    assert body["title"] == "Drywall sheets"
    assert body["amount"] == "125.50"
    assert body["job_site_id"] == sample["job_site_id"]

    fetched = client.get(f"/api/entries/{body['id']}")
    assert fetched.status_code == 200
    assert fetched.json()["category"] == "Materials"


def test_entry_requires_existing_job_site(client, sample):
    resp = client.post("/api/entries", json={**sample, "job_site_id": 9999})
    assert resp.status_code == 422


def test_list_filters_by_category(client, sample):
    client.post("/api/entries", json=sample)
    client.post("/api/entries", json={**sample, "category": "Labor", "amount": "80.00"})

    labor = client.get("/api/entries", params={"category": "Labor"}).json()
    assert [e["category"] for e in labor] == ["Labor"]


def test_list_filters_by_job_site(client, sample):
    other = client.post("/api/job-sites", json={"name": "Oak Ave Deck"}).json()["id"]
    client.post("/api/entries", json=sample)
    client.post("/api/entries", json={**sample, "job_site_id": other})

    only_other = client.get("/api/entries", params={"job_site_id": other}).json()
    assert [e["job_site_id"] for e in only_other] == [other]


def test_update_entry(client, sample):
    entry_id = client.post("/api/entries", json=sample).json()["id"]
    resp = client.put(f"/api/entries/{entry_id}", json={**sample, "amount": "99.99"})
    assert resp.status_code == 200
    assert resp.json()["amount"] == "99.99"


def test_delete_entry(client, sample):
    entry_id = client.post("/api/entries", json=sample).json()["id"]
    assert client.delete(f"/api/entries/{entry_id}").status_code == 204
    assert client.get(f"/api/entries/{entry_id}").status_code == 404


def test_summary_groups_by_category(client, sample):
    client.post("/api/entries", json=sample)
    client.post("/api/entries", json={**sample, "amount": "24.50"})
    client.post("/api/entries", json={**sample, "category": "Labor", "amount": "80.00"})

    summary = {s["category"]: s for s in client.get("/api/entries/summary").json()}
    assert summary["Materials"]["total"] == "150.00"
    assert summary["Materials"]["count"] == 2
    assert summary["Labor"]["count"] == 1


def test_summary_filters_by_job_site(client, sample):
    other = client.post("/api/job-sites", json={"name": "Oak Ave Deck"}).json()["id"]
    client.post("/api/entries", json=sample)
    client.post("/api/entries", json={**sample, "job_site_id": other, "amount": "10.00"})

    summary = client.get("/api/entries/summary", params={"job_site_id": other}).json()
    assert summary == [{"category": "Materials", "total": "10.00", "count": 1}]


def test_rejects_invalid_entry(client, sample):
    resp = client.post("/api/entries", json={**sample, "title": ""})
    assert resp.status_code == 422
