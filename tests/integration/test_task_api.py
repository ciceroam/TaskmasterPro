from fastapi.testclient import TestClient


class TestHealthEndpoint:
    def test_health_returns_ok(self, client: TestClient) -> None:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}


class TestCreateTaskEndpoint:
    def test_creates_task_successfully(self, client: TestClient) -> None:
        response = client.post(
            "/api/v1/tasks/",
            json={"title": "Integration task", "description": "Created via API"},
        )
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Integration task"
        assert data["status"] == "pending"
        assert "id" in data

    def test_rejects_empty_title(self, client: TestClient) -> None:
        response = client.post("/api/v1/tasks/", json={"title": ""})
        assert response.status_code == 422

    def test_rejects_missing_title(self, client: TestClient) -> None:
        response = client.post("/api/v1/tasks/", json={"description": "no title"})
        assert response.status_code == 422


class TestListTasksEndpoint:
    def test_lists_all_tasks(self, client: TestClient) -> None:
        client.post("/api/v1/tasks/", json={"title": "A"})
        client.post("/api/v1/tasks/", json={"title": "B"})

        response = client.get("/api/v1/tasks/")
        assert response.status_code == 200
        assert len(response.json()) == 2

    def test_filters_by_status(self, client: TestClient) -> None:
        r = client.post("/api/v1/tasks/", json={"title": "Pending one"})
        task_id = r.json()["id"]
        client.post("/api/v1/tasks/", json={"title": "Also pending"})

        client.patch(f"/api/v1/tasks/{task_id}", json={"status": "completed"})

        pending = client.get("/api/v1/tasks/?status=pending").json()
        completed = client.get("/api/v1/tasks/?status=completed").json()

        assert len(pending) == 1
        assert len(completed) == 1


class TestGetTaskEndpoint:
    def test_gets_existing_task(self, client: TestClient) -> None:
        created = client.post("/api/v1/tasks/", json={"title": "Get me"}).json()
        response = client.get(f"/api/v1/tasks/{created['id']}")
        assert response.status_code == 200
        assert response.json()["title"] == "Get me"

    def test_returns_404_for_missing_task(self, client: TestClient) -> None:
        response = client.get("/api/v1/tasks/nonexistent")
        assert response.status_code == 404


class TestUpdateTaskEndpoint:
    def test_updates_task_title(self, client: TestClient) -> None:
        created = client.post("/api/v1/tasks/", json={"title": "Old"}).json()
        response = client.patch(
            f"/api/v1/tasks/{created['id']}", json={"title": "New"}
        )
        assert response.status_code == 200
        assert response.json()["title"] == "New"

    def test_updates_task_status(self, client: TestClient) -> None:
        created = client.post("/api/v1/tasks/", json={"title": "Do"}).json()
        response = client.patch(
            f"/api/v1/tasks/{created['id']}", json={"status": "completed"}
        )
        assert response.status_code == 200
        assert response.json()["status"] == "completed"

    def test_returns_404_for_missing_task(self, client: TestClient) -> None:
        response = client.patch("/api/v1/tasks/ghost", json={"title": "X"})
        assert response.status_code == 404


class TestDeleteTaskEndpoint:
    def test_deletes_existing_task(self, client: TestClient) -> None:
        created = client.post("/api/v1/tasks/", json={"title": "Delete me"}).json()
        response = client.delete(f"/api/v1/tasks/{created['id']}")
        assert response.status_code == 204

        get_response = client.get(f"/api/v1/tasks/{created['id']}")
        assert get_response.status_code == 404

    def test_returns_404_for_missing_task(self, client: TestClient) -> None:
        response = client.delete("/api/v1/tasks/nope")
        assert response.status_code == 404
