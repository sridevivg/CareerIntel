"""Tests for job endpoints."""
import pytest


class TestJobCRUD:
    def test_create_job(self, client, registered_user):
        resp = client.post("/api/jobs", headers=registered_user["headers"], json={
            "job_title": "Senior Python Developer",
            "company": "ACME Corp",
            "description": "We are looking for an experienced Python developer " * 5,
        })
        assert resp.status_code == 201
        data = resp.json()
        assert data["job_title"] == "Senior Python Developer"
        assert data["company"] == "ACME Corp"
        assert "id" in data
        return data

    def test_list_jobs(self, client, registered_user):
        # Create a job first
        client.post("/api/jobs", headers=registered_user["headers"], json={
            "job_title": "Data Engineer",
            "description": "Build data pipelines using Spark and Kafka " * 3,
        })
        resp = client.get("/api/jobs", headers=registered_user["headers"])
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)

    def test_get_job(self, client, registered_user):
        create_resp = client.post("/api/jobs", headers=registered_user["headers"], json={
            "job_title": "ML Engineer",
            "description": "Machine learning engineering role " * 5,
        })
        job_id = create_resp.json()["id"]
        resp = client.get(f"/api/jobs/{job_id}", headers=registered_user["headers"])
        assert resp.status_code == 200
        assert resp.json()["id"] == job_id

    def test_update_job(self, client, registered_user):
        create_resp = client.post("/api/jobs", headers=registered_user["headers"], json={
            "job_title": "Backend Developer",
            "description": "Building APIs " * 5,
        })
        job_id = create_resp.json()["id"]
        resp = client.put(f"/api/jobs/{job_id}", headers=registered_user["headers"], json={
            "job_title": "Senior Backend Developer",
        })
        assert resp.status_code == 200
        assert resp.json()["job_title"] == "Senior Backend Developer"

    def test_delete_job(self, client, registered_user):
        create_resp = client.post("/api/jobs", headers=registered_user["headers"], json={
            "job_title": "Delete Me",
            "description": "This job will be deleted " * 5,
        })
        job_id = create_resp.json()["id"]
        resp = client.delete(f"/api/jobs/{job_id}", headers=registered_user["headers"])
        assert resp.status_code == 204

    def test_job_not_found(self, client, registered_user):
        resp = client.get(
            "/api/jobs/00000000-0000-0000-0000-000000000000",
            headers=registered_user["headers"],
        )
        assert resp.status_code == 404

    def test_job_ownership(self, client, registered_user):
        """User B should not access User A's job."""
        create_resp = client.post("/api/jobs", headers=registered_user["headers"], json={
            "job_title": "Private Job",
            "description": "This is private " * 5,
        })
        job_id = create_resp.json()["id"]

        # Create User B
        user_b_resp = client.post("/api/auth/register", json={
            "full_name": "User B",
            "email": "userb_jobs@example.com",
            "password": "SecurePass123!",
        })
        user_b_token = user_b_resp.json()["access_token"]

        resp = client.get(
            f"/api/jobs/{job_id}",
            headers={"Authorization": f"Bearer {user_b_token}"},
        )
        assert resp.status_code == 403

    def test_create_job_no_auth(self, client):
        resp = client.post("/api/jobs", json={
            "job_title": "No Auth",
            "description": "Should fail " * 5,
        })
        assert resp.status_code == 401
