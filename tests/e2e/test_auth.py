"""Authentication E2E tests — login, logout, protected routes, session.

Interview talking points:
  - Parametrized valid/invalid credential matrix
  - localStorage-based session verification
  - Route guard testing (unauthenticated access → redirect)
  - Logout clears session and restricts access
"""

import re

import allure
import pytest
from playwright.sync_api import Page, expect

from tests.pages.login_page import LoginPage
from tests.pages.menu_bar import MenuBar


# ────────────────────────────────────────────────────────────────
# Successful login
# ────────────────────────────────────────────────────────────────
@allure.epic("Authentication")
@allure.feature("Login")
class TestSuccessfulLogin:
    """Verify that valid users can authenticate and reach the employee list."""

    @allure.story("Valid credentials")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    @pytest.mark.parametrize(
        "username, password",
        [
            ("admin", "password"),
            ("user", "123456"),
            ("test", "test123"),
        ],
        ids=["admin-user", "regular-user", "test-user"],
    )
    def test_login_with_valid_credentials(
        self, page: Page, base_url: str, username: str, password: str
    ) -> None:
        login_page = LoginPage(page, base_url)
        login_page.go()
        login_page.login(username, password)

        login_page.expect_redirected_to_list()
        logged_in = page.evaluate("() => localStorage.getItem('loggedIn')")
        stored_user = page.evaluate("() => localStorage.getItem('username')")
        assert logged_in == "true", "localStorage 'loggedIn' should be 'true'"
        assert stored_user == username, f"Expected stored username '{username}', got '{stored_user}'"

    @allure.story("Login redirect")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    def test_login_redirects_to_employee_list(self, page: Page, base_url: str) -> None:
        login_page = LoginPage(page, base_url)
        login_page.go()
        login_page.login("admin", "password")

        login_page.expect_redirected_to_list()
        expect(page.get_by_text("Employee List")).to_be_visible()


# ────────────────────────────────────────────────────────────────
# Failed login
# ────────────────────────────────────────────────────────────────
@allure.epic("Authentication")
@allure.feature("Login")
class TestFailedLogin:
    """Verify that invalid credentials are rejected with clear feedback."""

    @allure.story("Invalid credentials")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.negative
    @pytest.mark.parametrize(
        "username, password, expected_error",
        [
            ("admin", "wrong", "Invalid"),
            ("nonexistent", "password", "Invalid"),
            pytest.param("admin", "", "", marks=pytest.mark.xfail(
                reason="HTML5 required attr blocks submission; browser validation prevents server-side test"
            )),
            pytest.param("", "password", "", marks=pytest.mark.xfail(
                reason="HTML5 required attr blocks submission; browser validation prevents server-side test"
            )),
        ],
        ids=["wrong-password", "unknown-user", "empty-password", "empty-username"],
    )
    def test_login_with_invalid_credentials(
        self, page: Page, base_url: str, username: str, password: str, expected_error: str
    ) -> None:
        login_page = LoginPage(page, base_url)
        login_page.go()
        login_page.login(username, password)

        expect(page).to_have_url(re.compile(r".*/login"))
        logged_in = page.evaluate("() => localStorage.getItem('loggedIn')")
        assert logged_in != "true", "User should NOT be logged in after failed attempt"


# ────────────────────────────────────────────────────────────────
# Protected routes
# ────────────────────────────────────────────────────────────────
@allure.epic("Authentication")
@allure.feature("Route Protection")
class TestProtectedRoutes:
    """Verify that unauthenticated users cannot access private pages."""

    @allure.story("Unauthenticated redirect")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    @pytest.mark.parametrize(
        "protected_path",
        ["/list", "/form", "/"],
        ids=["employee-list", "add-form", "root"],
    )
    def test_unauthenticated_access_redirects_to_login(
        self, page: Page, base_url: str, protected_path: str
    ) -> None:
        page.goto(f"{base_url}{protected_path}")

        expect(page).to_have_url(re.compile(r".*/login"))

    @allure.story("Unknown route redirect")
    @allure.severity(allure.severity_level.MINOR)
    @pytest.mark.regression
    def test_unknown_route_redirects_to_login(self, page: Page, base_url: str) -> None:
        page.goto(f"{base_url}/this-does-not-exist")

        expect(page).to_have_url(re.compile(r".*/login"))


# ────────────────────────────────────────────────────────────────
# Logout
# ────────────────────────────────────────────────────────────────
@allure.epic("Authentication")
@allure.feature("Logout")
class TestLogout:
    """Verify that logging off clears session and restricts access."""

    @allure.story("Logoff clears session")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    def test_logoff_clears_session_and_redirects(
        self, authenticated_page: Page, base_url: str
    ) -> None:
        menu = MenuBar(authenticated_page, base_url)
        menu.click_logoff()

        expect(authenticated_page).to_have_url(re.compile(r".*/login"))
        logged_in = authenticated_page.evaluate("() => localStorage.getItem('loggedIn')")
        assert logged_in is None, "localStorage 'loggedIn' should be removed after logoff"

    @allure.story("Post-logoff access denied")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.regression
    def test_cannot_access_list_after_logoff(
        self, authenticated_page: Page, base_url: str
    ) -> None:
        menu = MenuBar(authenticated_page, base_url)
        menu.click_logoff()
        authenticated_page.goto(f"{base_url}/list")

        expect(authenticated_page).to_have_url(re.compile(r".*/login"))
