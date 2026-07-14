"""Fixed version of the originally flaky login tests (Part 1 of the case study).

Compare against docs/flaky_test_analysis.md for the full before/after reasoning.
"""
import os
import pytest
from src.web.pages.login_page import LoginPage
from src.web.pages.dashboard_page import DashboardPage


@pytest.mark.smoke
def test_user_login(page):
    login_page = LoginPage(page, "company1.workflowpro.com")
    login_page.login(
        email=os.environ.get("COMPANY1_EMAIL", "admin@company1.com"),
        password=os.environ.get("COMPANY1_PASSWORD", "password123"),
    )

    dashboard = DashboardPage(page, "company1.workflowpro.com")
    dashboard.wait_for_loaded()
    assert dashboard.page.locator(".welcome-message").is_visible()


@pytest.mark.smoke
def test_multi_tenant_access(page):
    login_page = LoginPage(page, "company2.workflowpro.com")
    login_page.login(
        email=os.environ.get("COMPANY2_EMAIL", "user@company2.com"),
        password=os.environ.get("COMPANY2_PASSWORD", "password123"),
    )

    dashboard = DashboardPage(page, "company2.workflowpro.com")
    dashboard.wait_for_project_list_loaded()

    names = dashboard.get_all_project_names()
    assert len(names) > 0, "Expected at least one project card to render"
    for name in names:
        assert "Company2" in name
