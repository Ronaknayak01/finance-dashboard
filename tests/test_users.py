"""Tests for user management endpoints."""


class TestGetMe:
    def test_get_me_authenticated(self, client, viewer_headers):
        resp = client.get("/api/users/me", headers=viewer_headers)
        assert resp.status_code == 200
        assert resp.json()["role"] == "viewer"

    def test_get_me_unauthenticated(self, client):
        resp = client.get("/api/users/me")
        assert resp.status_code == 401  # No Bearer token


class TestListUsers:
    def test_admin_can_list_users(self, client, admin_headers):
        resp = client.get("/api/users/", headers=admin_headers)
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)

    def test_viewer_cannot_list_users(self, client, viewer_headers):
        resp = client.get("/api/users/", headers=viewer_headers)
        assert resp.status_code == 403

    def test_analyst_cannot_list_users(self, client, analyst_headers):
        resp = client.get("/api/users/", headers=analyst_headers)
        assert resp.status_code == 403


class TestUpdateUser:
    def test_admin_can_update_user(self, client, admin_headers, viewer_headers):
        # Get viewer user ID
        me = client.get("/api/users/me", headers=viewer_headers).json()
        resp = client.patch(
            f"/api/users/{me['id']}",
            headers=admin_headers,
            json={"full_name": "Updated Name"},
        )
        assert resp.status_code == 200
        assert resp.json()["full_name"] == "Updated Name"

    def test_admin_can_deactivate_user(self, client, admin_headers, viewer_headers):
        me = client.get("/api/users/me", headers=viewer_headers).json()
        resp = client.patch(
            f"/api/users/{me['id']}",
            headers=admin_headers,
            json={"is_active": False},
        )
        assert resp.status_code == 200
        assert resp.json()["is_active"] is False

    def test_viewer_cannot_update_user(self, client, viewer_headers):
        resp = client.patch(
            "/api/users/1",
            headers=viewer_headers,
            json={"full_name": "Hacker"},
        )
        assert resp.status_code == 403


class TestDeleteUser:
    def test_admin_can_delete_user(self, client, admin_headers, viewer_headers):
        me = client.get("/api/users/me", headers=viewer_headers).json()
        resp = client.delete(f"/api/users/{me['id']}", headers=admin_headers)
        assert resp.status_code == 204

    def test_viewer_cannot_delete_user(self, client, viewer_headers):
        resp = client.delete("/api/users/1", headers=viewer_headers)
        assert resp.status_code == 403
