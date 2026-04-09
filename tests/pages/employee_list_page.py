"""Page object for the Employee List page (/list)."""

from playwright.sync_api import Page, Locator, expect

from tests.pages.base_page import BasePage


class EmployeeListPage(BasePage):
    """Encapsulates the employee table, search, and CRUD dialogs."""

    PATH = "/list"

    def __init__(self, page: Page, base_url: str = "http://localhost:5173") -> None:
        super().__init__(page, base_url)
        self.search_input = page.get_by_label("Search employees")
        self.add_employee_button = page.get_by_role("button", name="+ Add Employee")
        self.table = page.get_by_role("table")

    def go(self) -> None:
        self.navigate(self.PATH)

    # ---- Table helpers ----

    def get_table_rows(self) -> Locator:
        """Return all data rows (excludes header)."""
        return self.table.locator("tbody tr")

    def get_row_by_name(self, name: str) -> Locator:
        """Return the table row containing the given employee name."""
        return self.table.locator("tbody tr", has_text=name)

    def get_cell_texts(self, row: Locator) -> dict:
        """Extract cell values from a table row as a dict."""
        cells = row.locator("td")
        return {
            "id": cells.nth(0).inner_text(),
            "name": cells.nth(1).inner_text(),
            "email": cells.nth(2).inner_text(),
            "position": cells.nth(3).inner_text(),
        }

    def expect_row_count(self, count: int) -> None:
        expect(self.get_table_rows()).to_have_count(count)

    def expect_empty_state(self) -> None:
        expect(self.page.get_by_text("No employees found.")).to_be_visible()

    # ---- Search ----

    def search(self, query: str) -> None:
        self.search_input.fill(query)

    def clear_search(self) -> None:
        self.search_input.clear()

    # ---- Row actions ----

    def click_view(self, name: str) -> None:
        self.get_row_by_name(name).get_by_role("button", name="View").click()

    def click_edit(self, name: str) -> None:
        self.get_row_by_name(name).get_by_role("button", name="Edit").click()

    def click_delete(self, name: str) -> None:
        self.get_row_by_name(name).get_by_role("button", name="Delete").click()

    # ---- Add Employee dialog ----

    def open_add_dialog(self) -> None:
        self.add_employee_button.click()

    def fill_employee_form(self, name: str, email: str, position: str) -> None:
        """Fill the name/email/position fields inside a dialog form."""
        dialog = self.page.get_by_role("dialog")
        dialog.get_by_label("Name").fill(name)
        dialog.get_by_label("Email").fill(email)
        dialog.get_by_label("Position").fill(position)

    def submit_employee_form(self) -> None:
        dialog = self.page.get_by_role("dialog")
        dialog.get_by_role("button", name="Add Employee").click()

    # ---- View dialog assertions ----

    def expect_view_dialog(self, name: str, email: str, position: str) -> None:
        dialog = self.page.get_by_role("dialog")
        expect(dialog.get_by_text("Employee Details")).to_be_visible()
        expect(dialog.get_by_text(name)).to_be_visible()
        expect(dialog.get_by_text(email)).to_be_visible()
        expect(dialog.get_by_text(position)).to_be_visible()

    def close_view_dialog(self) -> None:
        dialog = self.page.get_by_role("dialog")
        dialog.get_by_role("button", name="Close").click()

    # ---- Edit dialog ----

    def edit_employee_in_dialog(self, name: str, email: str, position: str) -> None:
        dialog = self.page.get_by_role("dialog")
        dialog.get_by_label("Name").clear()
        dialog.get_by_label("Name").fill(name)
        dialog.get_by_label("Email").clear()
        dialog.get_by_label("Email").fill(email)
        dialog.get_by_label("Position").clear()
        dialog.get_by_label("Position").fill(position)

    def submit_edit_form(self) -> None:
        dialog = self.page.get_by_role("dialog")
        dialog.get_by_role("button", name="Update Employee").click()

    # ---- Delete dialog ----

    def confirm_delete(self) -> None:
        dialog = self.page.get_by_role("dialog")
        dialog.get_by_role("button", name="Delete").click()

    def cancel_delete(self) -> None:
        dialog = self.page.get_by_role("dialog")
        dialog.get_by_role("button", name="Cancel").click()

    def expect_delete_confirmation(self, name: str) -> None:
        dialog = self.page.get_by_role("dialog")
        expect(dialog.get_by_text(f"delete employee {name}", exact=False)).to_be_visible()

    # ---- Success / Error feedback ----

    def expect_success_snackbar(self, text: str) -> None:
        snackbar = self.page.get_by_role("alert").filter(has_text=text)
        expect(snackbar).to_be_visible()

    def expect_error_alert(self, text: str) -> None:
        alert = self.page.get_by_role("alert").filter(has_text=text)
        expect(alert).to_be_visible()
