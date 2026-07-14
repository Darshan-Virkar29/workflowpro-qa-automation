"""Endpoint wrapper for /api/v1/projects."""
from src.api.client import APIClient


class ProjectsAPI:
    def __init__(self, base_url: str, token: str, tenant_id: str):
        self.client = APIClient(base_url, token, tenant_id)

    def create_project(self, name: str, description: str = "", team_members=None) -> dict:
        resp = self.client.post(
            "/api/v1/projects",
            json={"name": name, "description": description, "team_members": team_members or []},
        )
        return resp.json()

    def get_project(self, project_id) -> dict:
        resp = self.client.get(f"/api/v1/projects/{project_id}")
        return resp.json()

    def delete_project(self, project_id) -> None:
        self.client.delete(f"/api/v1/projects/{project_id}")

    def get_project_expect_forbidden(self, project_id) -> int:
        """Used for tenant-isolation checks — returns the status code without raising,
        since a 403/404 here is the *expected*, correct outcome."""
        import requests
        url = f"{self.client.base_url}/api/v1/projects/{project_id}"
        resp = self.client.session.get(url, timeout=10)
        return resp.status_code
