"""Page object for the standalone Add Employee page (/form)."""

from playwright.sync_api import Page, expect

from tests.pages.base_page import BasePage


class EmployeeFormPage(BasePage):
    """Encapsulates the standalone /form route for adding employees."""

    PATH = "/form"

    def __init__(self, page: Page, base_url: str = "http://localhost:5173") -> None:
        super().__init__(page, base_url)
        self.name_input = page.get_by_label("Name")
        self.email_input = page.get_by_label("Email")
        self.position_input = page.get_by_label("Position")
        self.submit_button = page.get_by_role("button", name="Add Employee")

    def go(self) -> None:
        self.navigate(self.PATH)

    def fill_and_submit(self, name: str, email: str, position: str) -> None:
        self.name_input.fill(name)
        self.email_input.fill(email)
        self.position_input.fill(position)
        self.submit_button.click()

    def expect_success_message(self) -> None:
        alert = self.page.get_by_role("alert").filter(has_text="successfully")
        expect(alert).to_be_visible()

    def expect_error_message(self, text: str) -> None:
        alert = self.page.get_by_role("alert").filter(has_text=text)
        expect(alert).to_be_visible()

    def expect_fields_cleared(self) -> None:
        expect(self.name_input).to_have_value("")
        expect(self.email_input).to_have_value("")
        expect(self.position_input).to_have_value("")
