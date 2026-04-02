"""Tests for financial record endpoints."""
import pytest


SAMPLE_RECORD = {
    "amount": 1500.50,
    "type": "income",
    "category": "Salary",
    "date": "2025-03-15",
    "description": "March salary",
}


class TestCreateRecord:
    def test_admin_can_create(self, client, admin_headers):
        resp = client.post("/api/records/", headers=admin_headers, json=SAMPLE_RECORD)
        assert resp.status_code == 201
        data = resp.json()
        assert data["amount"] == 1500.50
        assert data["type"] == "income"
        assert data["category"] == "Salary"

    def test_viewer_cannot_create(self, client, viewer_headers):
        resp = client.post("/api/records/", headers=viewer_headers, json=SAMPLE_RECORD)
        assert resp.status_code == 403

    def test_analyst_cannot_create(self, client, analyst_headers):
        resp = client.post("/api/records/", headers=analyst_headers, json=SAMPLE_RECORD)
        assert resp.status_code == 403

    def test_create_invalid_amount(self, client, admin_headers):
        bad = {**SAMPLE_RECORD, "amount": -100}
        resp = client.post("/api/records/", headers=admin_headers, json=bad)
        assert resp.status_code == 422

    def test_create_missing_fields(self, client, admin_headers):
        resp = client.post("/api/records/", headers=admin_headers, json={"amount": 100})
        assert resp.status_code == 422


class TestListRecords:
    def test_analyst_can_list(self, client, admin_headers, analyst_headers):
        # Create some records as admin
        client.post("/api/records/", headers=admin_headers, json=SAMPLE_RECORD)
        resp = client.get("/api/records/", headers=analyst_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert "items" in data
        assert data["total"] >= 1

    def test_viewer_cannot_list_records(self, client, viewer_headers):
        resp = client.get("/api/records/", headers=viewer_headers)
        assert resp.status_code == 403

    def test_filter_by_type(self, client, admin_headers):
        client.post("/api/records/", headers=admin_headers, json=SAMPLE_RECORD)
        expense = {**SAMPLE_RECORD, "type": "expense", "category": "Office Rent"}
        client.post("/api/records/", headers=admin_headers, json=expense)

        resp = client.get("/api/records/?type=income", headers=admin_headers)
        items = resp.json()["items"]
        assert all(r["type"] == "income" for r in items)

    def test_filter_by_date_range(self, client, admin_headers):
        client.post("/api/records/", headers=admin_headers, json=SAMPLE_RECORD)
        resp = client.get(
            "/api/records/?start_date=2025-03-01&end_date=2025-03-31",
            headers=admin_headers,
        )
        assert resp.status_code == 200

    def test_pagination(self, client, admin_headers):
        for _ in range(5):
            client.post("/api/records/", headers=admin_headers, json=SAMPLE_RECORD)
        resp = client.get("/api/records/?page=1&page_size=2", headers=admin_headers)
        data = resp.json()
        assert len(data["items"]) == 2
        assert data["total"] == 5
        assert data["total_pages"] == 3


class TestUpdateRecord:
    def test_admin_can_update(self, client, admin_headers):
        create_resp = client.post("/api/records/", headers=admin_headers, json=SAMPLE_RECORD)
        record_id = create_resp.json()["id"]
        resp = client.put(
            f"/api/records/{record_id}",
            headers=admin_headers,
            json={"amount": 2000},
        )
        assert resp.status_code == 200
        assert resp.json()["amount"] == 2000

    def test_analyst_cannot_update(self, client, admin_headers, analyst_headers):
        create_resp = client.post("/api/records/", headers=admin_headers, json=SAMPLE_RECORD)
        record_id = create_resp.json()["id"]
        resp = client.put(
            f"/api/records/{record_id}",
            headers=analyst_headers,
            json={"amount": 9999},
        )
        assert resp.status_code == 403


class TestDeleteRecord:
    def test_admin_can_soft_delete(self, client, admin_headers):
        create_resp = client.post("/api/records/", headers=admin_headers, json=SAMPLE_RECORD)
        record_id = create_resp.json()["id"]
        resp = client.delete(f"/api/records/{record_id}", headers=admin_headers)
        assert resp.status_code == 204

        # Deleted record should not appear in list
        list_resp = client.get("/api/records/", headers=admin_headers)
        ids = [r["id"] for r in list_resp.json()["items"]]
        assert record_id not in ids

    def test_viewer_cannot_delete(self, client, viewer_headers):
        resp = client.delete("/api/records/1", headers=viewer_headers)
        assert resp.status_code == 403
