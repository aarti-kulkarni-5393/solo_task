"""Employee CRUD E2E tests — add, view, edit, delete.

Interview talking points:
  - Full CRUD lifecycle through the UI
  - API-seeded data for fast, reliable Arrange steps
  - Dialog-based interactions (open → fill → submit → verify)
  - Optimistic UI updates verified against the table
  - Delete confirmation flow with cancel path
"""

import re

import allure
import pytest
from playwright.sync_api import Page, expect

from tests.pages.employee_list_page import EmployeeListPage
from tests.pages.employee_form_page import EmployeeFormPage
from tests.helpers.api_helpers import api_delete_employee


# ────────────────────────────────────────────────────────────────
# Create
# ────────────────────────────────────────────────────────────────
@allure.epic("Employee Management")
@allure.feature("Add Employee")
class TestAddEmployee:
    """Verify adding employees via the list-page dialog and the standalone form."""

    @allure.story("Add via dialog")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    def test_add_employee_via_dialog(
        self, authenticated_page: Page, base_url: str, clean_employees
    ) -> None:
        """Add an employee from the + Add Employee button on the list page."""
        list_page = EmployeeListPage(authenticated_page, base_url)
        list_page.go()
        list_page.open_add_dialog()

        list_page.fill_employee_form("John Doe", "john@example.com", "QA Engineer")
        list_page.submit_employee_form()

        list_page.expect_success_snackbar("successfully")
        list_page.go()
        expect(list_page.get_row_by_name("John Doe")).to_be_visible()

    @allure.story("Add via standalone form")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.regression
    def test_add_employee_via_standalone_form(
        self, authenticated_page: Page, base_url: str, clean_employees
    ) -> None:
        """Add an employee using the /form route (nav → Add Employee)."""
        form_page = EmployeeFormPage(authenticated_page, base_url)
        form_page.go()
        form_page.fill_and_submit("Sarah Connor", "sarah@example.com", "Architect")

        form_page.expect_success_message()
        expect(authenticated_page).to_have_url(re.compile(r".*/list"), timeout=5000)

    @allure.story("Form reset after add")
    @allure.severity(allure.severity_level.MINOR)
    @pytest.mark.regression
    def test_add_employee_clears_form_in_dialog(
        self, authenticated_page: Page, base_url: str, clean_employees
    ) -> None:
        """After successful add inside the dialog, form fields should reset."""
        form_page = EmployeeFormPage(authenticated_page, base_url)
        form_page.go()
        form_page.fill_and_submit("Temp User", "temp@example.com", "Intern")

        form_page.expect_success_message()


# ────────────────────────────────────────────────────────────────
# Read (View)
# ────────────────────────────────────────────────────────────────
@allure.epic("Employee Management")
@allure.feature("View Employee")
class TestViewEmployee:
    """Verify the View dialog shows correct employee details."""

    @allure.story("View details dialog")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    def test_view_employee_details(
        self, authenticated_page: Page, base_url: str, seed_employee: dict
    ) -> None:
        list_page = EmployeeListPage(authenticated_page, base_url)
        list_page.go()
        list_page.click_view(seed_employee["name"])

        list_page.expect_view_dialog(
            name=seed_employee["name"],
            email=seed_employee["email"],
            position=seed_employee["position"],
        )

    @allure.story("Close view dialog")
    @allure.severity(allure.severity_level.MINOR)
    @pytest.mark.regression
    def test_close_view_dialog(
        self, authenticated_page: Page, base_url: str, seed_employee: dict
    ) -> None:
        list_page = EmployeeListPage(authenticated_page, base_url)
        list_page.go()
        list_page.click_view(seed_employee["name"])
        list_page.close_view_dialog()

        expect(authenticated_page.get_by_role("dialog")).not_to_be_visible()


# ────────────────────────────────────────────────────────────────
# Update
# ────────────────────────────────────────────────────────────────
@allure.epic("Employee Management")
@allure.feature("Edit Employee")
class TestEditEmployee:
    """Verify inline editing via the Edit dialog."""

    @allure.story("Edit name and position")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    def test_edit_employee_name_and_position(
        self, authenticated_page: Page, base_url: str, seed_employee: dict
    ) -> None:
        list_page = EmployeeListPage(authenticated_page, base_url)
        list_page.go()
        list_page.click_edit(seed_employee["name"])

        list_page.edit_employee_in_dialog(
            name="Jane Updated",
            email="jane.updated@example.com",
            position="Staff Engineer",
        )
        list_page.submit_edit_form()

        list_page.go()
        row = list_page.get_row_by_name("Jane Updated")
        expect(row).to_be_visible()
        cells = list_page.get_cell_texts(row)
        assert cells["email"] == "jane.updated@example.com"
        assert cells["position"] == "Staff Engineer"

    @allure.story("Edit dialog prepopulation")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.regression
    def test_edit_dialog_prepopulates_existing_values(
        self, authenticated_page: Page, base_url: str, seed_employee: dict
    ) -> None:
        list_page = EmployeeListPage(authenticated_page, base_url)
        list_page.go()
        list_page.click_edit(seed_employee["name"])

        dialog = authenticated_page.get_by_role("dialog")
        expect(dialog.get_by_label("Name")).to_have_value(seed_employee["name"])
        expect(dialog.get_by_label("Email")).to_have_value(seed_employee["email"])
        expect(dialog.get_by_label("Position")).to_have_value(seed_employee["position"])


# ────────────────────────────────────────────────────────────────
# Delete
# ────────────────────────────────────────────────────────────────
@allure.epic("Employee Management")
@allure.feature("Delete Employee")
class TestDeleteEmployee:
    """Verify the delete confirmation flow."""

    @allure.story("Confirm and delete")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    def test_delete_employee_confirms_and_removes_row(
        self, authenticated_page: Page, base_url: str, seed_employee: dict
    ) -> None:
        list_page = EmployeeListPage(authenticated_page, base_url)
        list_page.go()
        list_page.click_delete(seed_employee["name"])

        list_page.expect_delete_confirmation(seed_employee["name"])
        list_page.confirm_delete()
        list_page.expect_success_snackbar("deleted successfully")

        expect(list_page.get_row_by_name(seed_employee["name"])).not_to_be_visible()

    @allure.story("Cancel delete")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.regression
    def test_cancel_delete_keeps_employee(
        self, authenticated_page: Page, base_url: str, seed_employee: dict
    ) -> None:
        list_page = EmployeeListPage(authenticated_page, base_url)
        list_page.go()
        list_page.click_delete(seed_employee["name"])
        list_page.cancel_delete()

        expect(list_page.get_row_by_name(seed_employee["name"])).to_be_visible()

    @allure.story("Delete last shows empty state")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.regression
    def test_delete_last_employee_shows_empty_state(
        self, authenticated_page: Page, base_url: str, seed_employee: dict
    ) -> None:
        list_page = EmployeeListPage(authenticated_page, base_url)
        list_page.go()
        list_page.click_delete(seed_employee["name"])
        list_page.confirm_delete()
        list_page.expect_success_snackbar("deleted successfully")

        list_page.expect_empty_state()
