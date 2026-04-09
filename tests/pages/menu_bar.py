"""Page object for the top navigation / menu bar component."""

from playwright.sync_api import Page, expect

from tests.pages.base_page import BasePage


class MenuBar(BasePage):
    """Encapsulates the AppBar navigation component."""

    def __init__(self, page: Page, base_url: str = "http://localhost:5173") -> None:
        super().__init__(page, base_url)
        self.app_title = page.get_by_role("heading", name="Employee Manager")
        self.add_employee_link = page.get_by_role("link", name="Add Employee")
        self.employee_list_link = page.get_by_role("link", name="Employee List")
        self.logoff_button = page.get_by_role("button", name="Logoff")
        self.login_link = page.get_by_role("link", name="Login")
        self.theme_toggle = page.get_by_role("button").locator("svg").first

    def click_add_employee(self) -> None:
        self.add_employee_link.click()

    def click_employee_list(self) -> None:
        self.employee_list_link.click()

    def click_logoff(self) -> None:
        self.logoff_button.click()

    def toggle_theme(self) -> None:
        self.page.locator("button:has(svg)").last.click()

    def expect_logged_in_nav(self) -> None:
        """Verify the nav shows authenticated links."""
        expect(self.add_employee_link).to_be_visible()
        expect(self.employee_list_link).to_be_visible()
        expect(self.logoff_button).to_be_visible()

    def expect_logged_out_nav(self) -> None:
        """Verify the nav shows only the Login link."""
        expect(self.login_link).to_be_visible()
        expect(self.logoff_button).not_to_be_visible()
