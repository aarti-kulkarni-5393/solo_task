"""Base page object providing shared navigation and utility methods."""

import re

from playwright.sync_api import Page, expect


class BasePage:
    """Every page object inherits from BasePage for common behavior."""

    def __init__(self, page: Page, base_url: str = "http://localhost:5173") -> None:
        self.page = page
        self.base_url = base_url

    def navigate(self, path: str = "/") -> None:
        self.page.goto(f"{self.base_url}{path}")

    def get_current_path(self) -> str:
        return self.page.url.replace(self.base_url, "")

    def expect_url_contains(self, path: str) -> None:
        expect(self.page).to_have_url(re.compile(rf".*{re.escape(path)}"))

    def get_heading(self, name: str):
        return self.page.get_by_role("heading", name=name)

    def get_alert_text(self) -> str:
        alert = self.page.get_by_role("alert")
        expect(alert).to_be_visible()
        return alert.inner_text()
