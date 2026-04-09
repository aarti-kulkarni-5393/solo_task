"""Shared fixtures for the Employee Manager Playwright test suite."""

import pytest
from playwright.sync_api import Page

from tests.helpers.api_helpers import (
    api_cleanup_all_employees,
    api_create_employee,
)

# ---------------------------------------------------------------------------
# Valid credentials for the hard-coded backend auth
# ---------------------------------------------------------------------------
VALID_USERNAME = "admin"
VALID_PASSWORD = "password"


# ---------------------------------------------------------------------------
# Data fixtures
# ---------------------------------------------------------------------------
@pytest.fixture()
def seed_employee() -> dict:
    """Create a single employee via API before the test and clean up after."""
    emp = api_create_employee(
        name="Jane Doe",
        email="jane.doe@example.com",
        position="Software Engineer",
    )
    yield emp
    try:
        from tests.helpers.api_helpers import api_delete_employee

        api_delete_employee(emp["id"])
    except Exception:
        pass


@pytest.fixture()
def seed_employees() -> list[dict]:
    """Create multiple employees for list/search tests; clean up after."""
    employees = [
        api_create_employee("Alice Johnson", "alice@example.com", "Designer"),
        api_create_employee("Bob Smith", "bob@example.com", "Developer"),
        api_create_employee("Charlie Brown", "charlie@example.com", "Manager"),
    ]
    yield employees
    for emp in employees:
        try:
            from tests.helpers.api_helpers import api_delete_employee

            api_delete_employee(emp["id"])
        except Exception:
            pass


@pytest.fixture()
def clean_employees():
    """Ensure no employees exist before and after the test."""
    api_cleanup_all_employees()
    yield
    api_cleanup_all_employees()


# ---------------------------------------------------------------------------
# Auth helper fixture
# ---------------------------------------------------------------------------
@pytest.fixture()
def authenticated_page(page: Page, base_url: str) -> Page:
    """Return a page that is already logged in as admin."""
    page.goto(f"{base_url}/login")
    page.get_by_label("Username").fill(VALID_USERNAME)
    page.get_by_label("Password").fill(VALID_PASSWORD)
    page.get_by_role("button", name="Login").click()
    page.wait_for_url("**/list")
    return page
