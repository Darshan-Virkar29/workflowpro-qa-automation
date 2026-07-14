"""Part 3 of the case study: API -> Web UI -> Mobile -> Tenant Isolation.

Business flow under test:
  1. Create a project via API (Tenant A)
  2. Verify it renders in the Web UI (Tenant A)
  3. Verify it renders on mobile via BrowserStack (Tenant A)
  4. Verify Tenant B cannot see it, in UI or API (tenant isolation)
"""
import os
import pytest
from src.api.endpoints.projects import ProjectsAPI
from src.web.pages.dashboard_page import DashboardPage

API_BASE_URL = os.environ.get("API_BASE_URL", "https://app.workflowpro.com")

TENANT_A = {"host": "company1.workflowpro.com", "tenant_id": "company1"}
TENANT_B = {"host": "company2.workflowpro.com", "tenant_id": "company2"}


@pytest.fixture
def project_factory(api_token):
    """Creates projects via API and guarantees teardown, even on assertion failure."""
    created = []

    def _create(tenant, name):
        api = ProjectsAPI(API_BASE_URL, api_token, tenant["tenant_id"])
        project = api.create_project(name, description="Automated integration test")
        created.append((api, project["id"]))
        return project

    yield _create

    for api, project_id in created:
        api.delete_project(project_id)


@pytest.mark.integration
def test_project_creation_flow_web(project_factory, unique_project_name, page):
    """API creation + Web UI verification (TC-08). Mobile step is exercised
    separately in test_project_creation_flow_mobile to keep BrowserStack sessions
    out of the fast local/PR run."""
    # 1. API layer
    project = project_factory(TENANT_A, unique_project_name)
    assert project["status"] == "active"

    # 2. Web UI layer
    dashboard = DashboardPage(page, TENANT_A["host"])
    dashboard.goto("/dashboard")
    dashboard.wait_for_project_visible(project["name"])
    assert dashboard.get_project_card(project["name"]).is_visible()

    # 3. Tenant isolation — UI layer (TC-10)
    dashboard_b = DashboardPage(page, TENANT_B["host"])
    dashboard_b.goto("/dashboard")
    dashboard_b.wait_for_project_list_loaded()
    assert not dashboard_b.has_project(project["name"]), (
        "Tenant isolation breach: Company2 dashboard can see Company1's project"
    )


@pytest.mark.integration
@pytest.mark.security
def test_project_creation_flow_api_isolation(project_factory, unique_project_name, api_token):
    """Tenant isolation — API layer (TC-07/TC-10). UI-only checks aren't sufficient
    proof of a security boundary, so this asserts it directly at the API too."""
    project = project_factory(TENANT_A, unique_project_name)

    api_b = ProjectsAPI(API_BASE_URL, api_token, TENANT_B["tenant_id"])
    status_code = api_b.get_project_expect_forbidden(project["id"])
    assert status_code in (403, 404)


@pytest.mark.integration
@pytest.mark.mobile
@pytest.mark.skipif(
    not os.environ.get("BROWSERSTACK_USERNAME"),
    reason="BrowserStack credentials not configured in this environment",
)
def test_project_creation_flow_mobile(project_factory, unique_project_name):
    """TC-09: project created via API is visible on a real mobile device."""
    from src.mobile.browserstack_client import start_mobile_session

    project = project_factory(TENANT_A, unique_project_name)

    session = start_mobile_session(device="iPhone 14", os_version="16", tenant_host=TENANT_A["host"])
    try:
        mobile_dashboard = session.dashboard_screen()
        assert mobile_dashboard.has_project(project["name"]), (
            "Project not visible on mobile within timeout"
        )
    finally:
        session.end()
