"""API-only tests: project CRUD and tenant-header enforcement (TC-05, 06, 07)."""
import os
import pytest
from src.api.endpoints.projects import ProjectsAPI

API_BASE_URL = os.environ.get("API_BASE_URL", "https://app.workflowpro.com")


@pytest.fixture
def projects_api_company1(api_token):
    return ProjectsAPI(API_BASE_URL, api_token, "company1")


@pytest.fixture
def projects_api_company2(api_token):
    return ProjectsAPI(API_BASE_URL, api_token, "company2")


@pytest.mark.api
def test_create_project_returns_active_status(projects_api_company1, unique_project_name):
    project = None
    try:
        project = projects_api_company1.create_project(unique_project_name)
        assert project["status"] == "active"
        assert project["name"] == unique_project_name
    finally:
        if project:
            projects_api_company1.delete_project(project["id"])


@pytest.mark.api
def test_created_project_is_retrievable_same_tenant(projects_api_company1, unique_project_name):
    project = projects_api_company1.create_project(unique_project_name)
    try:
        fetched = projects_api_company1.get_project(project["id"])
        assert fetched["id"] == project["id"]
    finally:
        projects_api_company1.delete_project(project["id"])


@pytest.mark.api
@pytest.mark.security
def test_cross_tenant_project_access_is_forbidden(
    projects_api_company1, projects_api_company2, unique_project_name
):
    """TC-07: a project created under Tenant A must not be fetchable with Tenant B's header."""
    project = projects_api_company1.create_project(unique_project_name)
    try:
        status_code = projects_api_company2.get_project_expect_forbidden(project["id"])
        assert status_code in (403, 404), (
            f"Expected 403/404 for cross-tenant access, got {status_code}"
        )
    finally:
        projects_api_company1.delete_project(project["id"])
