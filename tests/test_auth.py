"""Tests for authentication endpoints."""


class TestRegister:
    def test_register_success(self, client):
        resp = client.post(
            "/api/auth/register",
            json={
                "email": "new@example.com",
                "password": "securepass123",
                "full_name": "New User",
                "role": "viewer",
            },
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["email"] == "new@example.com"
        assert data["role"] == "viewer"
        assert "hashed_password" not in data

    def test_register_duplicate_email(self, client):
        payload = {
            "email": "dup@example.com",
            "password": "securepass123",
            "full_name": "Dup User",
        }
        client.post("/api/auth/register", json=payload)
        resp = client.post("/api/auth/register", json=payload)
        assert resp.status_code == 409

    def test_register_invalid_email(self, client):
        resp = client.post(
            "/api/auth/register",
            json={
                "email": "not-an-email",
                "password": "securepass123",
                "full_name": "Bad Email",
            },
        )
        assert resp.status_code == 422

    def test_register_short_password(self, client):
        resp = client.post(
            "/api/auth/register",
            json={
                "email": "short@example.com",
                "password": "abc",
                "full_name": "Short Pass",
            },
        )
        assert resp.status_code == 422


class TestLogin:
    def test_login_success(self, client):
        client.post(
            "/api/auth/register",
            json={
                "email": "login@example.com",
                "password": "securepass123",
                "full_name": "Login User",
            },
        )
        resp = client.post(
            "/api/auth/login",
            json={"email": "login@example.com", "password": "securepass123"},
        )
        assert resp.status_code == 200
        assert "access_token" in resp.json()

    def test_login_wrong_password(self, client):
        client.post(
            "/api/auth/register",
            json={
                "email": "wrong@example.com",
                "password": "securepass123",
                "full_name": "Wrong Pass",
            },
        )
        resp = client.post(
            "/api/auth/login",
            json={"email": "wrong@example.com", "password": "incorrect"},
        )
        assert resp.status_code == 401

    def test_login_nonexistent_user(self, client):
        resp = client.post(
            "/api/auth/login",
            json={"email": "ghost@example.com", "password": "nope"},
        )
        assert resp.status_code == 401
