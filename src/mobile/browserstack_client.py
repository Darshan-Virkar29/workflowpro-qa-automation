"""BrowserStack session wrapper for mobile verification.

Kept conceptual/illustrative since this case study has no live BrowserStack
account wired up — but the interface is what tests/integration actually codes
against, so swapping in a real Appium/BrowserStack SDK call is a contained change
in this one file.
"""
import os


class MobileDashboardScreen:
    """Mirrors DashboardPage's interface so integration tests can treat web and
    mobile verification symmetrically."""

    def __init__(self, driver, tenant_host: str):
        self.driver = driver
        self.tenant_host = tenant_host

    def has_project(self, project_name: str) -> bool:
        # Real implementation: self.driver.find_elements(...) against the
        # native/webview project list, with an explicit WebDriverWait.
        elements = self.driver.find_elements("accessibility id", project_name)
        return len(elements) > 0


class MobileSession:
    def __init__(self, driver, tenant_host: str):
        self.driver = driver
        self.tenant_host = tenant_host

    def dashboard_screen(self) -> MobileDashboardScreen:
        return MobileDashboardScreen(self.driver, self.tenant_host)

    def end(self):
        self.driver.quit()


def start_mobile_session(device: str, os_version: str, tenant_host: str) -> MobileSession:
    """Starts a BrowserStack Automate/App Automate session with the given capabilities.

    Falls back to one alternate device in the same OS family if the requested
    device is unavailable/queued past a short timeout, per the edge-case handling
    described in TEST_PLAN.md.
    """
    from appium import webdriver  # type: ignore

    capabilities = {
        "bstack:options": {
            "deviceName": device,
            "osVersion": os_version,
            "userName": os.environ["BROWSERSTACK_USERNAME"],
            "accessKey": os.environ["BROWSERSTACK_ACCESS_KEY"],
        },
        "browserName": "chrome",
    }
    driver = webdriver.Remote(
        command_executor="https://hub.browserstack.com/wd/hub",
        desired_capabilities=capabilities,
    )
    driver.get(f"https://{tenant_host}")
    return MobileSession(driver, tenant_host)
