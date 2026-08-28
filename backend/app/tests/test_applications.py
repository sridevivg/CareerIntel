"""Tests for application tracking endpoints."""


class TestApplications:
    def test_create_application(self, client, registered_user):
        resp = client.post("/api/applications", headers=registered_user["headers"], json={
            "company_name": "ACME Corp",
            "job_title": "Python Developer",
            "status": "Applied",
        })
        assert resp.status_code == 201
        data = resp.json()
        assert data["status"] == "Applied"
        assert data["company_name"] == "ACME Corp"

    def test_list_applications(self, client, registered_user):
        client.post("/api/applications", headers=registered_user["headers"], json={
            "company_name": "Corp A",
            "job_title": "Dev",
            "status": "Applied",
        })
        resp = client.get("/api/applications", headers=registered_user["headers"])
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)

    def test_update_status(self, client, registered_user):
        create = client.post("/api/applications", headers=registered_user["headers"], json={
            "company_name": "Corp B",
            "job_title": "SRE",
            "status": "Applied",
        })
        app_id = create.json()["id"]
        resp = client.put(
            f"/api/applications/{app_id}",
            headers=registered_user["headers"],
            json={"status": "Interview"},
        )
        assert resp.status_code == 200
        assert resp.json()["status"] == "Interview"

    def test_invalid_status(self, client, registered_user):
        resp = client.post("/api/applications", headers=registered_user["headers"], json={
            "company_name": "Corp C",
            "job_title": "Dev",
            "status": "InvalidStatus",
        })
        assert resp.status_code in (400, 422)

    def test_delete_application(self, client, registered_user):
        create = client.post("/api/applications", headers=registered_user["headers"], json={
            "company_name": "Corp D",
            "job_title": "Dev",
            "status": "Applied",
        })
        app_id = create.json()["id"]
        resp = client.delete(
            f"/api/applications/{app_id}",
            headers=registered_user["headers"],
        )
        assert resp.status_code == 204

    def test_application_ownership(self, client, registered_user):
        create = client.post("/api/applications", headers=registered_user["headers"], json={
            "company_name": "Private Corp",
            "job_title": "Dev",
            "status": "Applied",
        })
        app_id = create.json()["id"]

        user_b = client.post("/api/auth/register", json={
            "full_name": "User B",
            "email": "userb_apps@example.com",
            "password": "SecurePass123!",
        })
        user_b_token = user_b.json()["access_token"]

        resp = client.get(
            f"/api/applications/{app_id}",
            headers={"Authorization": f"Bearer {user_b_token}"},
        )
        assert resp.status_code == 403
