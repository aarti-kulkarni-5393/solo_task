"""Page object for the Login page (/login)."""

from playwright.sync_api import Page, expect

from tests.pages.base_page import BasePage


class LoginPage(BasePage):
    """Encapsulates all interactions with the login form."""

    PATH = "/login"

    def __init__(self, page: Page, base_url: str = "http://localhost:5173") -> None:
        super().__init__(page, base_url)
        self.username_input = page.get_by_label("Username")
        self.password_input = page.get_by_label("Password")
        self.login_button = page.get_by_role("button", name="Login")

    def go(self) -> None:
        self.navigate(self.PATH)

    def login(self, username: str, password: str) -> None:
        """Fill credentials and submit the login form."""
        self.username_input.fill(username)
        self.password_input.fill(password)
        self.login_button.click()

    def expect_login_heading_visible(self) -> None:
        expect(self.get_heading("Login")).to_be_visible()

    def expect_error_message(self, text: str) -> None:
        error = self.page.locator("p.MuiTypography-colorError, .MuiTypography-colorError")
        expect(error).to_be_visible()
        expect(error).to_contain_text(text)

    def expect_redirected_to_list(self) -> None:
        self.expect_url_contains("/list")
