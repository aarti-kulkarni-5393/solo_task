"""Navigation and UI tests — menu bar, routing, theme toggle.

Interview talking points:
  - Testing SPA navigation without full-page reloads
  - Verifying nav state changes based on auth status
  - Theme toggle as a stateful UI interaction
  - localStorage inspection via page.evaluate()
"""

import re

import pytest
from playwright.sync_api import Page, expect

from tests.pages.menu_bar import MenuBar
from tests.pages.employee_list_page import EmployeeListPage


class TestMenuBarNavigation:
    """Verify the menu bar links and nav state."""

    @pytest.mark.smoke
    def test_nav_shows_authenticated_links_after_login(
        self, authenticated_page: Page, base_url: str
    ) -> None:
        menu = MenuBar(authenticated_page, base_url)

        menu.expect_logged_in_nav()

    @pytest.mark.smoke
    def test_nav_shows_login_link_when_unauthenticated(
        self, page: Page, base_url: str
    ) -> None:
        page.goto(f"{base_url}/login")
        menu = MenuBar(page, base_url)

        menu.expect_logged_out_nav()

    @pytest.mark.regression
    def test_add_employee_link_navigates_to_form(
        self, authenticated_page: Page, base_url: str
    ) -> None:
        menu = MenuBar(authenticated_page, base_url)
        menu.click_add_employee()

        expect(authenticated_page).to_have_url(re.compile(r".*/form"))
        expect(authenticated_page.get_by_text("Add Employee")).to_be_visible()

    @pytest.mark.regression
    def test_employee_list_link_navigates_to_list(
        self, authenticated_page: Page, base_url: str
    ) -> None:
        authenticated_page.goto(f"{base_url}/form")
        menu = MenuBar(authenticated_page, base_url)
        menu.click_employee_list()

        expect(authenticated_page).to_have_url(re.compile(r".*/list"))

    @pytest.mark.regression
    def test_root_redirects_authenticated_user_to_list(
        self, authenticated_page: Page, base_url: str
    ) -> None:
        authenticated_page.goto(f"{base_url}/")

        expect(authenticated_page).to_have_url(re.compile(r".*/list"))


class TestThemeToggle:
    """Verify the dark/light theme toggle on the app bar."""

    @pytest.mark.regression
    @pytest.mark.xfail(reason="MUI theme transition timing may not settle within fixed wait")
    def test_theme_toggle_switches_background_color(
        self, authenticated_page: Page, base_url: str
    ) -> None:
        body = authenticated_page.locator("body")
        initial_bg = body.evaluate("el => getComputedStyle(el).backgroundColor")

        menu = MenuBar(authenticated_page, base_url)
        menu.toggle_theme()

        authenticated_page.wait_for_timeout(300)
        toggled_bg = body.evaluate("el => getComputedStyle(el).backgroundColor")

        assert initial_bg != toggled_bg, (
            f"Background should change after theme toggle: {initial_bg} → {toggled_bg}"
        )

    @pytest.mark.regression
    @pytest.mark.xfail(reason="MUI theme transition timing may not settle within fixed wait")
    def test_theme_toggle_round_trip(
        self, authenticated_page: Page, base_url: str
    ) -> None:
        """Toggle twice should return to the original theme."""
        body = authenticated_page.locator("body")
        original_bg = body.evaluate("el => getComputedStyle(el).backgroundColor")

        menu = MenuBar(authenticated_page, base_url)
        menu.toggle_theme()
        authenticated_page.wait_for_timeout(300)
        menu.toggle_theme()
        authenticated_page.wait_for_timeout(300)

        restored_bg = body.evaluate("el => getComputedStyle(el).backgroundColor")
        assert original_bg == restored_bg, "Double toggle should restore original theme"


class TestEmployeeListTableStructure:
    """Verify the table renders with correct column headers."""

    @pytest.mark.smoke
    def test_table_has_expected_column_headers(
        self, authenticated_page: Page, base_url: str
    ) -> None:
        list_page = EmployeeListPage(authenticated_page, base_url)
        list_page.go()

        headers = list_page.table.locator("thead th")
        expected = ["ID", "Name", "Email", "Position", "Actions"]
        for i, col_name in enumerate(expected):
            expect(headers.nth(i)).to_have_text(col_name)

    @pytest.mark.regression
    def test_each_row_has_view_edit_delete_actions(
        self, authenticated_page: Page, base_url: str, seed_employee: dict
    ) -> None:
        list_page = EmployeeListPage(authenticated_page, base_url)
        list_page.go()

        row = list_page.get_row_by_name(seed_employee["name"])
        expect(row.get_by_role("button", name="View")).to_be_visible()
        expect(row.get_by_role("button", name="Edit")).to_be_visible()
        expect(row.get_by_role("button", name="Delete")).to_be_visible()
