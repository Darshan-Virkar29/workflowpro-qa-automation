"""Shared pytest fixtures: browser lifecycle, env/tenant selection, API token."""
import os
import uuid
import pytest
from playwright.sync_api import sync_playwright

TENANTS = {
    "company1": {"host": "company1.workflowpro.com", "tenant_id": "company1"},
    "company2": {"host": "company2.workflowpro.com", "tenant_id": "company2"},
}


def pytest_addoption(parser):
    parser.addoption("--env", action="store", default="company1", help="Tenant to run against")


@pytest.fixture(scope="session")
def tenant(request):
    env_name = request.config.getoption("--env")
    return TENANTS[env_name]


@pytest.fixture(scope="function")
def browser_context():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1366, "height": 768})
        context.set_default_timeout(15_000)
        yield context
        context.close()
        browser.close()


@pytest.fixture(scope="function")
def page(browser_context, request):
    pg = browser_context.new_page()
    yield pg
    if hasattr(request.node, "rep_call") and request.node.rep_call.failed:
        os.makedirs("artifacts", exist_ok=True)
        pg.screenshot(path=f"artifacts/{request.node.name}.png")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, "rep_" + rep.when, rep)


@pytest.fixture(scope="session")
def api_token():
    return os.environ.get("API_TOKEN", "test-token")


@pytest.fixture
def unique_project_name():
    return f"QA-Test-{uuid.uuid4().hex[:8]}"
