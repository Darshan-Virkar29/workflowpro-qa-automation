"""Login page object — handles the optional 2FA step transparently."""
import os
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from src.web.pages.base_page import BasePage


class LoginPage(BasePage):
    def login(self, email: str, password: str):
        self.goto("/login")
        self.wait_and_fill("#email", email)
        self.wait_and_fill("#password", password)
        self.safe_click("#login-btn")
        self._handle_optional_2fa()

    def _handle_optional_2fa(self):
        """Not all accounts are 2FA-enrolled — wait briefly for the OTP field,
        but don't fail the test if it never appears."""
        otp_field = self.page.locator("#otp-code")
        try:
            otp_field.wait_for(state="visible", timeout=5_000)
        except PlaywrightTimeoutError:
            return  # no 2FA prompted for this account

        otp = os.environ.get("TEST_OTP_CODE", "")
        otp_field.fill(otp)
        self.safe_click("#otp-submit-btn")
