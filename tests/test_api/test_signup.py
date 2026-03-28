"""Tests for signup API endpoints."""

import pytest
from fastapi.testclient import TestClient


def test_signup_step1_create_user(client: TestClient, test_user_data):
    """Test user account creation."""
    response = client.post(
        "/api/v1/auth/signup/step1",
        json=test_user_data
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "user_id" in data
    assert data["next_step"] == "pendrive_setup"


def test_signup_step1_duplicate_username(client: TestClient, test_user_data):
    """Test duplicate username rejection."""
    # Create first user
    client.post("/api/v1/auth/signup/step1", json=test_user_data)
    
    # Try to create user with same username
    response = client.post(
        "/api/v1/auth/signup/step1",
        json={
            "username": test_user_data["username"],
            "email": "different@example.com"
        }
    )
    assert response.status_code == 400


def test_signup_step1_duplicate_email(client: TestClient, test_user_data):
    """Test duplicate email rejection."""
    # Create first user
    client.post("/api/v1/auth/signup/step1", json=test_user_data)
    
    # Try to create user with same email
    response = client.post(
        "/api/v1/auth/signup/step1",
        json={
            "username": "differentuser",
            "email": test_user_data["email"]
        }
    )
    assert response.status_code == 400


def test_signup_step1_invalid_email(client: TestClient):
    """Test invalid email format."""
    response = client.post(
        "/api/v1/auth/signup/step1",
        json={
            "username": "testuser",
            "email": "invalid_email"
        }
    )
    assert response.status_code == 422


def test_signup_step1_short_username(client: TestClient):
    """Test username length validation."""
    response = client.post(
        "/api/v1/auth/signup/step1",
        json={
            "username": "ab",
            "email": "test@example.com"
        }
    )
    assert response.status_code == 422


@pytest.mark.asyncio
def test_signup_complete_flow(client: TestClient, test_user_data):
    """Test complete signup flow (without hardware)."""
    # Step 1: Create user
    resp1 = client.post("/api/v1/auth/signup/step1", json=test_user_data)
    assert resp1.status_code == 200
    user_id = resp1.json()["user_id"]
    
    # We would continue with steps 2-4 here but they require hardware
    assert user_id is not None
