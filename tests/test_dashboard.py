"""Tests for dashboard summary endpoint."""


SAMPLE_RECORDS = [
    {"amount": 5000, "type": "income", "category": "Salary", "date": "2025-03-01"},
    {"amount": 3000, "type": "income", "category": "Freelance", "date": "2025-03-15"},
    {"amount": 1200, "type": "expense", "category": "Office Rent", "date": "2025-03-05"},
    {"amount": 800, "type": "expense", "category": "Utilities", "date": "2025-03-10"},
    {"amount": 200, "type": "expense", "category": "Supplies", "date": "2025-02-20"},
]


class TestDashboardSummary:
    def _seed_records(self, client, admin_headers):
        for r in SAMPLE_RECORDS:
            client.post("/api/records/", headers=admin_headers, json=r)

    def test_viewer_can_access_summary(self, client, admin_headers, viewer_headers):
        self._seed_records(client, admin_headers)
        resp = client.get("/api/dashboard/summary", headers=viewer_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["total_income"] == 8000
        assert data["total_expenses"] == 2200
        assert data["net_balance"] == 5800
        assert data["record_count"] == 5

    def test_analyst_can_access_summary(self, client, admin_headers, analyst_headers):
        self._seed_records(client, admin_headers)
        resp = client.get("/api/dashboard/summary", headers=analyst_headers)
        assert resp.status_code == 200

    def test_admin_can_access_summary(self, client, admin_headers):
        self._seed_records(client, admin_headers)
        resp = client.get("/api/dashboard/summary", headers=admin_headers)
        assert resp.status_code == 200

    def test_unauthenticated_cannot_access(self, client):
        resp = client.get("/api/dashboard/summary")
        assert resp.status_code == 401

    def test_summary_has_category_totals(self, client, admin_headers, viewer_headers):
        self._seed_records(client, admin_headers)
        resp = client.get("/api/dashboard/summary", headers=viewer_headers)
        data = resp.json()
        categories = {c["category"] for c in data["category_totals"]}
        assert "Salary" in categories
        assert "Office Rent" in categories

    def test_summary_has_monthly_trends(self, client, admin_headers, viewer_headers):
        self._seed_records(client, admin_headers)
        resp = client.get("/api/dashboard/summary", headers=viewer_headers)
        data = resp.json()
        assert len(data["monthly_trends"]) > 0
        assert "month" in data["monthly_trends"][0]

    def test_summary_has_recent_activity(self, client, admin_headers, viewer_headers):
        self._seed_records(client, admin_headers)
        resp = client.get("/api/dashboard/summary", headers=viewer_headers)
        data = resp.json()
        assert len(data["recent_activity"]) > 0

    def test_empty_database_returns_zeros(self, client, viewer_headers):
        resp = client.get("/api/dashboard/summary", headers=viewer_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["total_income"] == 0
        assert data["total_expenses"] == 0
        assert data["net_balance"] == 0
        assert data["record_count"] == 0
