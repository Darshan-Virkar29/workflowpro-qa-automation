"""Base Page Object: shared navigation + tenant-aware wait helpers."""

TENANT_TIMEOUTS_MS = {
    "company1.workflowpro.com": 10_000,
    "company2.workflowpro.com": 20_000,  # slower tenant, needs more headroom
}
DEFAULT_TIMEOUT_MS = 15_000


class BasePage:
    def __init__(self, page, tenant_host: str):
        self.page = page
        self.tenant_host = tenant_host
        self.timeout = TENANT_TIMEOUTS_MS.get(tenant_host, DEFAULT_TIMEOUT_MS)

    @property
    def base_url(self) -> str:
        return f"https://{self.tenant_host}"

    def goto(self, path: str = ""):
        self.page.goto(f"{self.base_url}{path}")

    def safe_click(self, selector: str):
        locator = self.page.locator(selector)
        locator.wait_for(state="visible", timeout=self.timeout)
        locator.click()

    def wait_and_fill(self, selector: str, value: str):
        locator = self.page.locator(selector)
        locator.wait_for(state="visible", timeout=self.timeout)
        locator.fill(value)
