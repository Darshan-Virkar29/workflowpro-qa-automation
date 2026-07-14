"""Dashboard page object — project list rendering & tenant-scoped assertions."""
from src.web.pages.base_page import BasePage


class DashboardPage(BasePage):
    def wait_for_loaded(self):
        self.page.wait_for_url("**/dashboard", timeout=self.timeout)
        self.page.locator(".welcome-message").wait_for(state="visible", timeout=self.timeout)

    def wait_for_project_visible(self, project_name: str):
        self.page.locator(".project-card", has_text=project_name).wait_for(
            state="visible", timeout=self.timeout
        )

    def wait_for_project_list_loaded(self):
        self.page.wait_for_selector(".project-card", state="visible", timeout=self.timeout)
        self.page.wait_for_load_state("networkidle")

    def get_project_card(self, project_name: str):
        return self.page.locator(".project-card", has_text=project_name)

    def has_project(self, project_name: str) -> bool:
        return self.get_project_card(project_name).count() > 0

    def get_all_project_names(self) -> list:
        cards = self.page.locator(".project-card").all()
        return [c.text_content() for c in cards]
