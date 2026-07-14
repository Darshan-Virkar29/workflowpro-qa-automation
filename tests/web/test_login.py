"""Web-layer tests: login variations (TC-01, 02, 03)."""
import os
import pytest
from src.web.pages.login_page import LoginPage
from src.web.pages.dashboard_page import DashboardPage


@pytest.mark.web
def test_valid_login_redirects_to_dashboard(page):
    login_page = LoginPage(page, "company1.workflowpro.com")
    login_page.login(
        email=os.environ.get("COMPANY1_EMAIL", "admin@company1.com"),
        password=os.environ.get("COMPANY1_PASSWORD", "password123"),
    )
    dashboard = DashboardPage(page, "company1.workflowpro.com")
    dashboard.wait_for_loaded()
    assert "/dashboard" in page.url


@pytest.mark.web
def test_invalid_credentials_show_error_no_redirect(page):
    login_page = LoginPage(page, "company1.workflowpro.com")
    login_page.goto("/login")
    login_page.wait_and_fill("#email", "admin@company1.com")
    login_page.wait_and_fill("#password", "wrong-password")
    login_page.safe_click("#login-btn")

    error_banner = page.locator(".login-error")
    error_banner.wait_for(state="visible", timeout=10_000)
    assert error_banner.is_visible()
    assert "/dashboard" not in page.url
