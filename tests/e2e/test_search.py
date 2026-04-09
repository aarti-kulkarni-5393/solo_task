"""Employee search / filtering E2E tests.

Interview talking points:
  - Client-side filtering across multiple columns (name, email, position)
  - Tests seeded via API for speed; UI only used for the Act/Assert steps
  - Edge cases: partial match, case-insensitive, no results, clear filter
"""

import allure
import pytest
from playwright.sync_api import Page, expect

from tests.pages.employee_list_page import EmployeeListPage


@allure.epic("Employee Management")
@allure.feature("Search & Filter")
class TestSearch:
    """Verify the real-time search filter on the employee list."""

    @allure.story("Filter by name")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    def test_search_filters_by_name(
        self, authenticated_page: Page, base_url: str, seed_employees: list[dict]
    ) -> None:
        list_page = EmployeeListPage(authenticated_page, base_url)
        list_page.go()

        list_page.search("Alice")

        list_page.expect_row_count(1)
        expect(list_page.get_row_by_name("Alice Johnson")).to_be_visible()

    @allure.story("Filter by email")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    def test_search_filters_by_email(
        self, authenticated_page: Page, base_url: str, seed_employees: list[dict]
    ) -> None:
        list_page = EmployeeListPage(authenticated_page, base_url)
        list_page.go()

        list_page.search("bob@example.com")

        list_page.expect_row_count(1)
        expect(list_page.get_row_by_name("Bob Smith")).to_be_visible()

    @allure.story("Filter by position")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.regression
    def test_search_filters_by_position(
        self, authenticated_page: Page, base_url: str, seed_employees: list[dict]
    ) -> None:
        list_page = EmployeeListPage(authenticated_page, base_url)
        list_page.go()

        list_page.search("Manager")

        list_page.expect_row_count(1)
        expect(list_page.get_row_by_name("Charlie Brown")).to_be_visible()

    @allure.story("Case-insensitive search")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.regression
    def test_search_is_case_insensitive(
        self, authenticated_page: Page, base_url: str, seed_employees: list[dict]
    ) -> None:
        list_page = EmployeeListPage(authenticated_page, base_url)
        list_page.go()

        list_page.search("aLiCe")

        list_page.expect_row_count(1)

    @allure.story("Partial match")
    @allure.severity(allure.severity_level.MINOR)
    @pytest.mark.regression
    def test_search_partial_match(
        self, authenticated_page: Page, base_url: str, seed_employees: list[dict]
    ) -> None:
        list_page = EmployeeListPage(authenticated_page, base_url)
        list_page.go()

        list_page.search("e")

        row_count = list_page.get_table_rows().count()
        assert row_count >= 1, "Partial match 'e' should return at least one result"

    @allure.story("No results")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.smoke
    def test_search_no_results(
        self, authenticated_page: Page, base_url: str, seed_employees: list[dict]
    ) -> None:
        list_page = EmployeeListPage(authenticated_page, base_url)
        list_page.go()

        list_page.search("zzz_nonexistent_zzz")

        list_page.expect_empty_state()

    @allure.story("Clear search restores list")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.regression
    def test_clear_search_restores_full_list(
        self, authenticated_page: Page, base_url: str, seed_employees: list[dict]
    ) -> None:
        list_page = EmployeeListPage(authenticated_page, base_url)
        list_page.go()

        list_page.search("Alice")
        list_page.expect_row_count(1)

        list_page.clear_search()
        row_count = list_page.get_table_rows().count()
        assert row_count >= 3, "Clearing search should restore at least 3 seeded employees"
